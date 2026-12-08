"""食物草圖總表：python art/foods_sheet.py <圖層資料夾> <輸出.png>
每種裁到食物本身、統一寬度，4 欄排開並標名字。"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
NAMES = [('shaobing', '豆漿燒餅'), ('western', '西式早餐'), ('fantuan', '飯糰'), ('zhou', '鹹粥'), ('brunch', '早午餐'), ('danbing', '蛋餅'),
         ('bento', '便當'), ('mianguan', '麵店'), ('niurou', '牛肉麵'), ('don', '丼飯'), ('bibim', '韓式料理'), ('pho', '越式河粉'),
         ('sanbei', '熱炒'), ('yakiniku', '燒肉'), ('pasta', '義大利麵'), ('custom', '自訂')]
src, out = sys.argv[1], sys.argv[2]; C, W, H = 4, 300, 290
f = ImageFont.truetype('C:/Windows/Fonts/msjhbd.ttc', 22)
sheet = Image.new('RGB', (C*W, (len(NAMES)+C-1)//C*H), '#FFF6EA'); d = ImageDraw.Draw(sheet)
for i, (n, label) in enumerate(NAMES):
    im = Image.open(os.path.join(src, n+'_object.png')).convert('RGBA'); im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox())
    k = min(240/im.width, 200/im.height); im = im.resize((round(im.width*k), round(im.height*k)), Image.LANCZOS)
    x, y = i % C*W, i//C*H
    sheet.paste(im, (x+(W-im.width)//2, y+225-im.height), im); d.text((x+W//2, y+258), label, '#4A2C23', f, anchor='mm')
sheet.save(out); print('ok', out)
