import test from 'node:test';
import assert from 'node:assert/strict';
import { DISTRICTS } from '../src/districts.js';
import { findStores } from '../src/stores.js';
import * as d from '../src/draw.js';
const at = (h, m = 0) => new Date(2026, 11, 1, h, m);
test('22 縣市、368 行政區、同縣市不重複', () => {
  assert.equal(Object.keys(DISTRICTS).length, 22);
  assert.equal(Object.values(DISTRICTS).flat().length, 368);
  for (const l of Object.values(DISTRICTS)) assert.equal(new Set(l).size, l.length);
});
test('時段邊界', () => {
  for (const [h, m, e] of [[4, 59, 'dinner'], [5, 0, 'breakfast'], [9, 59, 'breakfast'], [10, 0, 'lunch'], [15, 59, 'lunch'], [16, 0, 'dinner']])
    assert.equal(d.mealAt(at(h, m)), e);
});
test('跨夜營業與時間未確認', () => {
  const s = { hoursKnown: true, open: 1020, close: 1500 };
  assert.equal(d.openState(s, 30), 'open');
  assert.equal(d.openState(s, 60), 'closed');
  assert.equal(d.openState({ ...s, hoursKnown: false }, 60), 'unknown');
});
test('兩則 5.0 不會贏過 800 則 4.6', () =>
  assert.ok(d.fairRating({ rating: 5, reviews: 2 }) < d.fairRating({ rating: 4.6, reviews: 800 })));
test('一輪不重複，抽完重來，空籤筒回 null', () => {
  const pool = [1, 2, 3].map(id => ({ id })), seen = new Set();
  const got = [1, 2, 3].map(() => d.draw(pool, seen).store.id);
  assert.equal(new Set(got).size, 3);
  assert.equal(d.draw(pool, seen).newRound, true);
  assert.equal(d.draw([], seen).store, null);
});
test('抽籤機率均等', () => {
  const pool = [0, 1, 2, 3].map(id => ({ id })), n = [0, 0, 0, 0];
  for (let i = 0; i < 40000; i++) n[d.draw(pool, new Set()).store.id]++;
  n.forEach(x => assert.ok(Math.abs(x - 10000) < 600, String(n)));
});
test('篩選', async () => {
  const stores = await findStores('臺南市東區', 'lunch');
  assert.deepEqual(stores, await findStores('臺南市東區', 'lunch'));
  const o = { radius: 1000, openOnly: true, minRating: 4, minute: 750 };
  const c = d.candidates(stores, o);
  assert.ok(c.length > 0);
  assert.ok(c.every(s => s.distance <= 1000 && d.fairRating(s) >= 4 && d.openState(s, 750) !== 'closed'));
  assert.ok(!d.candidates(stores, { ...o, removed: [c[0].id] }).includes(c[0]));
});
test('每個整點、每個行政區，預設條件都有店可抽', async () => {
  for (const [c, list] of Object.entries(DISTRICTS)) for (const x of list) for (let h = 0; h < 24; h++) {
    const meal = d.mealAt(at(h));
    const pool = d.candidates(await findStores(c + x, meal), { radius: 1000, openOnly: true, minRating: 0, minute: d.minuteFor(meal, at(h)) });
    assert.ok(pool.length > 0, `${c}${x} ${h} 點`);
  }
});

test('不要的原因：太遠、太貴、這類', () => {
  const s = [
    { id: 'a', kind: '火鍋', distance: 500, price: 2, rating: 4, reviews: 9 },
    { id: 'b', kind: '拉麵', distance: 500, price: 1, rating: 4, reviews: 9 },
    { id: 'c', kind: '火鍋', distance: 100, price: null, rating: 4, reviews: 9 }];
  const ids = o => d.candidates(s, o).map(x => x.id).sort().join('');
  assert.equal(ids({ nearer: 500 }), 'c');
  assert.equal(ids({ cheaper: 2 }), 'bc');
  assert.equal(ids({ maxPrice: 1 }), 'bc');
  assert.equal(ids({ roundAvoid: ['火鍋'] }), 'b');
  assert.equal(ids({ avoid: ['拉麵'] }), 'ac');
});
test('放寬建議：按下去真的有那麼多家', async () => {
  const stores = await findStores('臺南市東區', 'lunch');
  for (const radius of [500, 1000, 3000]) for (const minRating of [0, 4.3, 5]) for (const avoid of [[], ['便當', '麵店', '牛肉麵', '丼飯', '韓式料理', '越式河粉', '蔬食']]) {
    const o = { ...d.RELAXED, radius, minRating, avoid, maxPrice: 1, openOnly: true, minute: 750, nearer: 50 };
    const r = d.relaxations(stores, o);
    assert.ok(r.length > 0);
    for (const x of r) assert.equal(d.candidates(stores, { ...o, ...x.patch }).length, x.count);
  }
});

test('心情是疊加，取消就還原', async () => {
  const stores = await findStores('臺南市東區', 'dinner');
  const o = { ...d.RELAXED, minute: 1110 };
  const ids = x => d.candidates(stores, x).map(s => s.id);
  const before = ids(o);
  const m = d.candidates(stores, { ...o, moods: ['lazy', 'cheap', 'light'] });
  assert.ok(m.every(s => s.distance <= 500 && (s.price === null || s.price === 1) && !d.MOODS.light.avoid.includes(s.kind)));
  assert.deepEqual(ids({ ...o, moods: [] }), before);
});
test('固定與自訂不受條件影響，但不要和永久不要有效', async () => {
  const stores = await findStores('X', 'lunch');
  const far = stores.reduce((a, b) => (a.distance > b.distance ? a : b));
  const custom = { id: 'custom-1', custom: true, name: '阿姨家', kind: '自訂', meals: ['lunch'] };
  const o = { radius: 1, openOnly: true, minRating: 5, minute: 0, where: 'X', meal: 'lunch',
    pins: [{ store: far, where: 'X', meal: 'lunch' }], customs: [custom] };
  const ids = x => d.candidates(stores, { ...o, ...x }).map(s => s.id);
  assert.deepEqual(ids({}), [far.id, 'custom-1']);
  assert.deepEqual(ids({ where: 'Y' }), ['custom-1']);
  assert.deepEqual(ids({ meal: 'dinner' }), []);
  assert.deepEqual(ids({ removed: [far.id] }), ['custom-1']);
  assert.deepEqual(ids({ blocked: [{ store: custom }] }), [far.id]);
  assert.equal(new Set(ids(d.RELAXED)).size, ids(d.RELAXED).length);
});
test('最近吃過減半、還想吃 1.5 倍，實際抽的比例相符', () => {
  const now = 1e12, A = { id: 'a', kind: '火鍋' }, B = { id: 'b', kind: '拉麵' };
  const ctx = { eaten: [{ id: 'z', kind: '火鍋', time: now - 6 * 86400e3 }], liked: ['b'], now };
  assert.equal(d.weightOf(A, ctx), 0.5);
  assert.equal(d.weightOf(A, { ...ctx, now: now + 2 * 86400e3 }), 1);
  assert.equal(d.weightOf(B, ctx), 1.5);
  let a = 0;
  for (let i = 0; i < 40000; i++) if (d.draw([A, B], new Set(), Math.random, s => d.weightOf(s, ctx)).store === A) a++;
  assert.ok(Math.abs(a - 10000) < 600, String(a));
});
test('打烊倒數含跨夜', () => {
  const s = { hoursKnown: true, open: 1020, close: 1500 };
  assert.equal(d.closesIn(s, 1380), 120);
  assert.equal(d.closesIn(s, 30), 30);
  assert.equal(d.closesIn(s, 90), null);
  assert.equal(d.closesIn({ ...s, hoursKnown: false }, 1380), null);
});
