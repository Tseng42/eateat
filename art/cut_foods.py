"""食物圖裁切壓縮：python art/cut_foods.py
讀 art/foods/layers/{名字}_object.png（Blender 算出的去背、不含地面影子那層），
裁到食物本身、統一寬度，存成 assets/foods/{名字}.webp，並寫出 src/foods.js。
食物在結果頁是浮在蛋殼上方，所以刻意不帶影子。"""
import os, json
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
# 店家類型 → 檔名。之後量產的食物加在這裡。
KINDS = {'滷肉飯': 'luroufan', '拉麵': 'ramen', '火鍋': 'hotpot', '蔬食': 'veg',
         '豆漿燒餅': 'shaobing', '西式早餐': 'western', '飯糰': 'fantuan', '鹹粥': 'zhou', '早午餐': 'brunch', '蛋餅': 'danbing',
         '便當': 'bento', '麵店': 'mianguan', '牛肉麵': 'niurou', '丼飯': 'don', '韓式料理': 'bibim', '越式河粉': 'pho',
         '熱炒': 'sanbei', '燒肉': 'yakiniku', '義大利麵': 'pasta', '自訂': 'custom'}
W = 360                                   # 結果頁顯示約 180px 寬，2 倍給高解析度螢幕
out = os.path.join(root, 'assets', 'foods'); os.makedirs(out, exist_ok=True)
ratio = {}
for kind, n in KINDS.items():
    im = Image.open(os.path.join(here, 'foods', 'layers', n + '_object.png')).convert('RGBA')
    im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox())
    im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
    im.save(os.path.join(out, n + '.webp'), quality=86, method=6)
    ratio[n] = round(im.height / im.width, 4)
    print(n, im.size, os.path.getsize(os.path.join(out, n + '.webp')) // 1024, 'KB')
with open(os.path.join(root, 'src', 'foods.js'), 'w', encoding='utf-8') as f:
    f.write('// 由 art/cut_foods.py 產生，不要手改。店家類型 → [檔名, 高寬比]\n')
    f.write('export const FOODS = ' + json.dumps({k: [v, ratio[v]] for k, v in KINDS.items()}, ensure_ascii=False) + ';\n')
