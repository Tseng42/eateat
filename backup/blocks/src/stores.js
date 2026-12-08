// 虛構店家產生器。第 2 步接 Google Places 時，只要換掉 findStores()。
export const MEALS = { breakfast: '早餐', lunch: '午餐', dinner: '晚餐' };
export const PRICES = { 1: '200 元以下', 2: '200 到 500 元', 3: '500 元以上' };
export const KINDS = {
  breakfast: ['豆漿燒餅', '西式早餐', '飯糰', '鹹粥', '早午餐', '蛋餅'],
  lunch: ['便當', '麵店', '牛肉麵', '丼飯', '韓式料理', '越式河粉', '蔬食'],
  dinner: ['火鍋', '熱炒', '滷肉飯', '拉麵', '燒肉', '義大利麵', '蔬食'],
};
const NAMES = '三隻貓 慢半拍 綠桌子 第八張椅 小雨傘 大湯匙 月亮背面 兩個碗 紅板凳 回頭見 半杯水 阿舟師 轉角燈 午後三刻 銀色鍋蓋 木頭人 不趕時間 藍拖鞋 有點餓 風吹紙'.split(' ');
function rng(text) {
  let h = 2166136261;
  for (const c of text) h = Math.imul(h ^ c.codePointAt(0), 16777619);
  return () => {
    h = (h + 0x6d2b79f5) | 0;
    let t = Math.imul(h ^ (h >>> 15), 1 | h);
    t ^= t + Math.imul(t ^ (t >>> 7), 61 | t);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
// 附近搜尋一次最多 20 家，原型也維持 20 家，免得接真資料後落差太大。
export async function findStores(area, meal) {
  const r = rng(area + meal);
  const between = (a, b) => a + r() * (b - a);
  const half = n => Math.round(n / 30) * 30;
  return NAMES.map((name, i) => {
    const kind = KINDS[meal][Math.floor(r() * KINDS[meal].length)];
    const [open, close] = {
      breakfast: [between(300, 420), between(660, 840)],
      lunch: [between(600, 690), between(840, 1260)],
      dinner: [between(960, 1050), between(1260, 1560)],
    }[meal].map(half);
    // 部分店家全天或深夜營業，交界時段和半夜才有店可抽。
    const extra = r();
    return {
      id: `demo-${area}-${meal}-${i}`, name, kind,
      open: i < 4 || extra < 0.3 ? { breakfast: 300, lunch: 540, dinner: 660 }[meal] : open,
      close: i < 4 || extra < 0.3 ? { breakfast: 840, lunch: 1260, dinner: 1740 }[meal] : close,
      hoursKnown: r() > 0.12,
      rating: Math.round(between(3.4, 5) * 10) / 10,
      reviews: Math.round(Math.exp(between(0.7, 7.5))),
      distance: Math.round((80 + r() ** 1.6 * (i < 4 ? 880 : 2800)) / 10) * 10,
      price: r() < 0.15 ? null : 1 + Math.floor(r() * 3), // null：價位未知
    };
  });
}
