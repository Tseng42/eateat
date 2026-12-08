export function mealAt(date) {
  const h = date.getHours();
  return h >= 5 && h < 10 ? 'breakfast' : h >= 10 && h < 16 ? 'lunch' : 'dinner';
}
// 選的時段就是現在 → 用現在時間；否則用該時段的代表時間。
export function minuteFor(meal, date) {
  if (meal === mealAt(date)) return date.getHours() * 60 + date.getMinutes();
  return { breakfast: 480, lunch: 750, dinner: 1110 }[meal];
}
export function openState(store, minute) {
  if (!store.hoursKnown) return 'unknown';
  const inside = m => m >= store.open && m < store.close;
  return inside(minute) || inside(minute + 1440) ? 'open' : 'closed';
}
// 評論少的店往中間拉：相當於每家先墊 50 則 4.0 星。
export const fairRating = s => (s.rating * s.reviews + 4.0 * 50) / (s.reviews + 50);
// 條件：openOnly、minRating、radius、maxPrice（0 不限）、avoid 是使用者設定；
// nearer、cheaper、roundAvoid、removed 是這一輪「不要」累積的排除。價位未知的店不會被價位條件排除。
export const RELAXED = { openOnly: false, minRating: 0, radius: 3000, maxPrice: 0, avoid: [], nearer: null, cheaper: null, roundAvoid: [], removed: [] };
const MINE = { pins: [], customs: [], blocked: [], where: '', meal: '', moods: [] };
export const MOODS = {
  lazy: { label: '懶得動', radius: 500 },
  cheap: { label: '省錢', maxPrice: 1 },
  light: { label: '清淡', avoid: ['火鍋', '熱炒', '燒肉', '拉麵', '滷肉飯', '牛肉麵', '韓式料理', '西式早餐'] },
};
// 心情是疊上去的，取消就回到原本的條件。
function withMoods(o) {
  const r = { ...o };
  for (const m of o.moods.map(k => MOODS[k])) {
    if (m.radius) r.radius = Math.min(r.radius, m.radius);
    if (m.maxPrice) r.maxPrice = r.maxPrice ? Math.min(r.maxPrice, m.maxPrice) : m.maxPrice;
    if (m.avoid) r.avoid = [...r.avoid, ...m.avoid];
  }
  return r;
}
export function candidates(stores, options) {
  const o = withMoods({ ...RELAXED, ...MINE, ...options });
  const gone = s => o.removed.includes(s.id) || o.blocked.some(x => x.store.id === s.id);
  // 固定的店和自訂的店不受條件影響，只有「不要」過的才不出現。
  const special = [
    ...o.pins.filter(p => p.where === o.where && p.meal === o.meal).map(p => p.store),
    ...o.customs.filter(c => c.meals.includes(o.meal)),
  ].filter(s => !gone(s));
  const ids = new Set(special.map(s => s.id));
  const normal = stores
    .filter(s => !gone(s) && !ids.has(s.id) && s.distance <= o.radius)
    .filter(s => !o.avoid.includes(s.kind) && !o.roundAvoid.includes(s.kind))
    .filter(s => o.nearer === null || s.distance < o.nearer)
    .filter(s => s.price == null || ((!o.maxPrice || s.price <= o.maxPrice) && (o.cheaper === null || s.price < o.cheaper)))
    .filter(s => !o.openOnly || openState(s, o.minute) !== 'closed')
    .filter(s => fairRating(s) >= o.minRating)
    .sort((x, y) => fairRating(y) - fairRating(x));
  return [...special, ...normal];
}
// 7 天內吃過同類型：機率減半。回饋「還想吃」的店：1.5 倍。
const WEEK = 7 * 86400e3;
export const recently = (s, eaten, now) =>
  eaten.some(e => now - e.time < WEEK && (s.custom ? e.id === s.id : e.kind === s.kind));
export const weightOf = (s, { eaten = [], liked = [], now }) =>
  (recently(s, eaten, now) ? 0.5 : 1) * (liked.includes(s.id) ? 1.5 : 1);
// 沒有店時的下一步：只放寬一項就有店的列出來；都不行才建議全部放寬。
export function relaxations(stores, o) {
  const round = { nearer: null, cheaper: null, roundAvoid: [], removed: [] };
  const list = [
    ['清除這一輪的排除', round], ['距離放寬到 1 公里', { radius: Math.max(o.radius, 1000) }],
    ['距離放寬到 3 公里', { radius: 3000 }], ['取消心情', { moods: [] }], ['評價改成不限', { minRating: 0 }], ['預算改成不限', { maxPrice: 0 }],
    ['沒營業的也抽', { openOnly: false }], ['清除不想吃的', { avoid: [] }],
  ];
  const measure = ([label, patch]) => ({ label, patch, count: candidates(stores, { ...o, ...patch }).length });
  const single = list.map(measure).filter(x => x.count > 0);
  return single.length ? single : [measure(['放寬全部條件', { ...RELAXED, moods: [] }])].filter(x => x.count > 0);
}
// 一輪抽完之前不重複。
export function draw(pool, drawn, random = Math.random, weight = () => 1) {
  let left = pool.filter(s => !drawn.has(s.id));
  const newRound = left.length === 0 && pool.length > 0;
  if (newRound) { pool.forEach(s => drawn.delete(s.id)); left = pool; }
  let x = random() * left.reduce((sum, s) => sum + weight(s), 0);
  const store = left.find(s => (x -= weight(s)) < 0) ?? left.at(-1) ?? null;
  if (store) drawn.add(store.id);
  return { store, newRound };
}
// 還有幾分鐘打烊；沒營業或時間未確認回 null。
export function closesIn(s, minute) {
  if (openState(s, minute) !== 'open') return null;
  return s.close - (minute >= s.open ? minute : minute + 1440);
}
export function mapsUrl(place, store) {
  return 'https://www.google.com/maps/search/?' +
    new URLSearchParams({ api: '1', query: [place, store.custom ? store.name : store.kind].filter(Boolean).join(' ') });
}
export function clock(m) {
  const t = m % 1440;
  return `${m >= 1440 ? '隔日 ' : ''}${String(Math.floor(t / 60)).padStart(2, '0')}:${String(t % 60).padStart(2, '0')}`;
}
