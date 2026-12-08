"""裁切、壓縮零件，並寫出位置表 src/parts.js：python art/cut_parts.py <分層圖資料夾>"""
import sys, os, json
from PIL import Image, ImageChops, ImageDraw
src = sys.argv[1]; root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); out = os.path.join(root, 'assets', 'machine'); os.makedirs(out, exist_ok=True)
info = json.load(open(f'{src}/p_info.json')); get = lambda n: Image.open(f'{src}/p_{n}.png').convert('RGBA')
W, H = 1200, 1500; X0, Y0, FW, FH = 140, 95, 950, 1370; SC = .66
pos, size = {}, 0
def save(im, name, q=86):
    global size
    p = os.path.join(out, name+'.webp'); im.save(p, 'WEBP', quality=q, alpha_quality=90, method=6); size += os.path.getsize(p)
def put(im, name, box, sc=SC):
    x0, y0, x1, y1 = box; pos[name] = [round(v, 3) for v in ((x0-X0)/FW*100, (y0-Y0)/FH*100, (x1-x0)/FW*100, (y1-y0)/FH*100)]
    im = im.crop(box); save(im.resize((round(im.width*sc), round(im.height*sc)), Image.LANCZOS), name)
frame = (X0, Y0, X0+FW, Y0+FH)
# 機身＋影子
obj, full = get('body'), get('shadow')
assert obj.size == (W, H), '要用 final 算的圖'
x0, y0, x1, y1 = obj.getchannel('A').point(lambda v: 255 if v > 128 else 0).getbbox()
ew, eh = int((x1-x0)*1.2), int((x1-x0)*.34)
fall = Image.radial_gradient('L').resize((ew, eh), Image.BICUBIC).point(lambda v: int(255*max(0, 1-v/178)**1.3*.9))
mask = Image.new('L', (W, H), 0); mask.paste(fall, ((x0+x1)//2-ew//2, y1-30-eh//2))
sh = Image.new('RGBA', (W, H), '#4A2C23'); sh.putalpha(ImageChops.multiply(full.getchannel('A'), mask)); sh.alpha_composite(obj)
put(sh, 'body', frame)
def tight(im, pad=4):
    a, b, c, d = im.getchannel('A').point(lambda v: 255 if v > 2 else 0).getbbox(); return a-pad, b-pad, c+pad, d+pad
for n in ('glass', 'front'): im = get(n); put(im, n, tight(im))
im = get('knob'); cx, cy = info['knob'][0]*W, info['knob'][1]*H; a, b, c, d = tight(im); r = int(max(cx-a, c-cx, cy-b, d-cy))+2
put(im, 'knob', (int(cx)-r, int(cy)-r, int(cx)+r, int(cy)+r))
# 燈：三組輪流，燈面＋光暈，放在一般透明圖裡
for k in range(3):
    g = Image.new('L', (W, H), 0); face = Image.new('L', (W, H), 0); d = ImageDraw.Draw(face)
    for i, (x, y, r) in enumerate(info['lamps']):
        if i % 3 != k: continue
        R = int(r*W*4.4); dot = Image.radial_gradient('L').resize((2*R, 2*R), Image.BICUBIC).point(lambda v: int(150*max(0, 1-v/178)**1.6))
        one = Image.new('L', (W, H), 0); one.paste(dot, (int(x*W)-R, int(y*H)-R)); g = ImageChops.screen(g, one)
        q = r*W*.96; d.ellipse((x*W-q, y*H-q, x*W+q, y*H+q), fill=235)
    im = Image.new('RGBA', (W, H), (255, 168, 70, 0)); im.putalpha(g); top = Image.new('RGBA', (W, H), (255, 236, 140, 0)); top.putalpha(face); im.alpha_composite(top)
    put(im, 'glow%d' % k, frame, .5)
for c in ('yolk', 'tomato', 'green', 'pink', 'blue'):
    im = get('egg_'+c); save(im.resize((300, 300), Image.LANCZOS), 'egg_'+c, 82); im = get('low_'+c); save(im.resize((300, 300), Image.LANCZOS), 'low_'+c, 82)
save(get('top').resize((300, 300), Image.LANCZOS), 'top', 82)
for i in range(3): save(get('puff%d' % i).resize((90, 90), Image.LANCZOS), 'puff%d' % i, 80)
pt = lambda p: [round((p[0]*W-X0)/FW*100, 3), round((p[1]*H-Y0)/FH*100, 3)]
(gx, gy), (gx1, gy1) = map(pt, info['glass']); (hx, hy), (hx1, hy1) = map(pt, info['hole'])
extra = dict(inside=[gx, gy, gx1-gx, gy1-gy], hole=[hx, hy, hx1-hx, hy1-hy], steam=pt(info['steam']), won=pt(info['won']), puff=round(info['puff'][0]*W/FW*100, 3))
with open(os.path.join(root, 'src', 'parts.js'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('// 由 art/cut_parts.py 產生：零件在機器框裡的位置，[左, 上, 寬, 高]，單位百分比\nexport const RATIO = %s;\nexport const PARTS = %s;\nexport const SPOT = %s;\n' % (round(FW/FH, 4), json.dumps(pos), json.dumps(extra)))
print('零件', len(os.listdir(out)), '張，共', size//1024, 'KB')
