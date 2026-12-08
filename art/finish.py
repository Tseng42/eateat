"""合成物件與影子，並做手機實際大小的對照圖：python art/finish.py <分層圖資料夾> <輸出資料夾>"""
import sys, os, json
from PIL import Image, ImageChops
src, out = sys.argv[1:3]
names = sys.argv[3:] or ['machine', 'luroufan']          # 可另外指定名稱
for n in names:
    obj, full = (Image.open(f'{src}/{n}_{k}.png').convert('RGBA') for k in ('object', 'shadow'))
    w, h = obj.size
    x0, y0, x1, y1 = obj.getchannel('A').point(lambda v: 255 if v > 128 else 0).getbbox()
    # 影子只留物件底部周圍，用平滑曲線淡出，邊界不會看得出來
    ew, eh = int((x1-x0)*1.75), int((x1-x0)*.8)
    fall = Image.radial_gradient('L').resize((ew, eh), Image.BICUBIC).point(lambda v: int(255*max(0, 1-v/180)**2*.9))
    mask = Image.new('L', (w, h), 0); mask.paste(fall, ((x0+x1)//2-ew//2, int(y1-(y1-y0)*.07)-eh//2))
    sh = Image.new('RGBA', (w, h), '#4A2C23'); sh.putalpha(ImageChops.multiply(full.getchannel('A'), mask))
    sh.alpha_composite(obj)
    # 燈的光暈：另存一層，大圖上用濾色疊在機器上、機器外面則淡淡一圈
    lamps = f'{src}/{n}_lamps.json'
    if os.path.exists(lamps):
        g = Image.new('L', (w, h), 0)
        for x, y, r in json.load(open(lamps)):
            R = int(r*w*5.2); dot = Image.radial_gradient('L').resize((2*R, 2*R), Image.BICUBIC).point(lambda v: int(190*max(0, 1-v/178)**1.5))
            box = (int(x*w)-R, int(y*h)-R); one = Image.new('L', (w, h), 0); one.paste(dot, box); g = ImageChops.screen(g, one)
        glow = Image.new('RGBA', (w, h), (255, 140, 40, 0)); glow.putalpha(g); glow.save(f'{out}/{n}_glow.png')
        a = sh.getchannel('A'); lit = ImageChops.screen(sh.convert('RGB'), Image.composite(Image.new('RGB', (w, h), (255, 140, 40)), Image.new('RGB', (w, h)), g))
        lit.putalpha(a); halo = glow.copy(); halo.putalpha(g.point(lambda v: v*8//10)); halo.alpha_composite(lit); sh = halo
    # 全透明的地方底下存奶白，免得不支援透明的看圖程式顯示成咖啡色
    clear = Image.new('RGBA', (w, h), (255, 246, 234, 0)); sh = Image.composite(sh, clear, sh.getchannel('A').point(lambda v: 255 if v else 0)); sh.save(f'{out}/{n}.png')
sheet = Image.new('RGB', (375, 330), '#FFF6EA')
for i, n in enumerate(names):
    im = Image.open(f'{out}/{n}.png'); k = Image.open(f'{src}/{n}_object.png').convert('RGBA').getchannel('A').point(lambda v: 255 if v > 128 else 0).getbbox()
    s = 160/(k[2]-k[0]); im = im.resize((round(im.width*s), round(im.height*s)), Image.LANCZOS)
    sheet.paste(im, (round(18+i*180-k[0]*s), round(165-(k[1]+k[3])/2*s)), im)
sheet.save(f'{out}/phone_size.png' if not sys.argv[3:] else f'{out}/phone_park.png')
