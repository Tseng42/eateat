"""食物打樣合成：python art/foods_finish.py <分層圖資料夾>
單張去背圖、四種並排的手機大小對照圖、從蛋裡出來的示意圖，都放在 art/foods/。"""
import sys, subprocess, os
from PIL import Image, ImageDraw, ImageFont
src = sys.argv[1]; here = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(here, 'foods')
subprocess.run([sys.executable, os.path.join(here, 'finish.py'), src, out, 'ramen', 'hotpot', 'veg'], check=True)
os.remove(os.path.join(out, 'phone_park.png'))                  # finish.py 的機台對照圖，這裡用不到
items = [('luroufan', os.path.join(here, 'luroufan.png'), '滷肉飯', 'tomato'), ('ramen', None, '拉麵', 'blue'), ('hotpot', None, '火鍋', 'green'), ('veg', None, '蔬食', 'pink')]
load = lambda p: Image.open(p).convert('RGBA')
# 四張都是同一個鏡頭距離，用同一個比例縮，大小才看得出真的差多少
k = 0.13
sheet = Image.new('RGB', (375, 150), '#FFF6EA')
for i, (n, p, _, _) in enumerate(items):
    im = load(p or os.path.join(out, n+'.png')); im = im.resize((round(im.width*k), round(im.height*k)), Image.LANCZOS)
    b = im.getchannel('A').point(lambda v: 255 if v > 128 else 0).getbbox()
    sheet.paste(im, (round(8+i*92+44-(b[0]+b[2])/2), round(140-b[3])), im)
sheet.save(os.path.join(out, 'phone_foods.png'))
f = ImageFont.truetype('C:/Windows/Fonts/msjhbd.ttc', 30); g = ImageFont.truetype('C:/Windows/Fonts/msjh.ttc', 20)
mock = Image.new('RGB', (1200, 500), '#8a6f63'); A = os.path.join(os.path.dirname(here), 'assets', 'machine')
for i, (n, p, name, c) in enumerate(items):
    card = Image.new('RGBA', (270, 480), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle((0, 282, 270, 480), 24, '#FFFBF4'); d.text((135, 345), name, '#4A2C23', f, anchor='mm'); d.text((135, 385), '店名在這裡', (119, 86, 74), g, anchor='mm')
    card.alpha_composite(load(f'{A}/top.webp').resize((120, 120)).rotate(-38, expand=True), (115, 165))
    card.alpha_composite(load(f'{A}/low_{c}.webp').resize((130, 130)), (55, 165))
    im = load(p or os.path.join(out, n+'.png')); im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 128 else 0).getbbox())
    im = im.resize((200, round(im.height*200/im.width)), Image.LANCZOS); card.alpha_composite(im, (120-im.width//2, 205-im.height))
    mock.paste(card, (i*300+15, 10), card)
mock.save(os.path.join(out, 'from_egg.png'))
print('done', sorted(os.listdir(out)))
