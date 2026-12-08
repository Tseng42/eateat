import { DISTRICTS } from './districts.js';
import { fillMachine, dispense, crack, reveal, resetMachine, steam } from './gacha.js';
import { FOODS } from './foods.js';
import { setFeel, wake } from './feel.js';
import { MEALS, KINDS, PRICES, findStores } from './stores.js';
import { MOODS, mealAt, minuteFor, openState, closesIn, candidates, relaxations, recently, weightOf, draw, mapsUrl, clock } from './draw.js';

const $ = id => document.getElementById(id);

// ---- 記住設定：只存在這台裝置。時段不記，每次依現在時間。----
const KEY = 'food-draw';
const SETTINGS = ['radius', 'minRating', 'maxPrice', 'openOnly', 'avoid', 'county', 'district', 'lastPick', 'pins', 'customs', 'blocked', 'wish', 'eaten', 'liked', 'feel'];
const state = {
  meal: mealAt(new Date()), here: false, radius: 1000, minRating: 0, maxPrice: 0, openOnly: true, avoid: [],
  county: Object.keys(DISTRICTS)[0], district: '', lastPick: null,
  moods: [], pins: [], customs: [], blocked: [], wish: [], eaten: [], liked: [], feel: false,
};
try {
  const saved = JSON.parse(localStorage.getItem(KEY)) ?? {};
  const ok = {
    radius: v => [500, 1000, 3000].includes(v), minRating: v => [0, 4, 4.3].includes(v),
    maxPrice: v => [0, 1, 2].includes(v), openOnly: v => typeof v === 'boolean', avoid: Array.isArray,
    county: v => Object.hasOwn(DISTRICTS, v), district: v => typeof v === 'string',
    lastPick: v => typeof v?.store?.name === 'string' && Number.isFinite(v.time),
  };
  const entries = v => Array.isArray(v) && v.every(x => typeof x?.store?.id === 'string' && typeof x.store.name === 'string');
  Object.assign(ok, {
    pins: entries, blocked: entries, wish: entries,
    customs: v => Array.isArray(v) && v.every(x => typeof x?.name === 'string' && Array.isArray(x.meals)),
    eaten: v => Array.isArray(v) && v.every(x => Number.isFinite(x?.time)), liked: Array.isArray, feel: v => typeof v === 'boolean',
  });
  for (const k of SETTINGS) if (ok[k](saved[k])) state[k] = saved[k];
} catch { /* 沒有或壞掉的紀錄就用預設 */ }
if (!DISTRICTS[state.county].includes(state.district)) state.district = DISTRICTS[state.county][0];
const save = () => {
  try { localStorage.setItem(KEY, JSON.stringify(Object.fromEntries(SETTINGS.map(k => [k, state[k]])))); } catch { /* 無痕模式 */ }
};

// ---- 這一輪：「就吃這家」或清除時結束。----
const freshRound = () => ({ nearer: null, cheaper: null, roundAvoid: [], removed: [] });
let round = freshRound(), drawn = new Set(), history = [], undoStack = [];
let where = ''; // 目前顯示的店屬於哪個地區
let stores = [], pool = [], current = null, busy = false, request = 0, drewOnce = false;

const place = () => (state.here ? '' : state.county + state.district);
const minute = () => minuteFor(state.meal, new Date());
const conditions = () => ({ ...state, ...round, minute: minute(), where: place() });
const weight = s => weightOf(s, { eaten: state.eaten, liked: state.liked, now: Date.now() });
const realMinute = () => new Date().getHours() * 60 + new Date().getMinutes();
const has = (key, s) => state[key].some(x => x.store.id === s.id);
const drop = (key, s) => { state[key] = state[key].filter(x => x.store.id !== s.id); };
const add = (key, s, at = where) => { drop(key, s); state[key] = [...state[key], { store: s, where: at, meal: state.meal }]; };
const facts = s => s.custom ? '自己加的' : `${s.kind}，${s.rating.toFixed(1)} 星（${s.reviews} 則），${s.distance} 公尺，${priceText(s)}`;
const priceText = s => (s.price ? PRICES[s.price] : '價位未知');
const el = (tag, text, props = {}) => Object.assign(document.createElement(tag), { textContent: text, ...props });

function set(patch) {
  for (const [k, v] of Object.entries(patch)) (k in round ? round : state)[k] = v;
  save();
  syncControls();
  refresh();
}

// ---- 條件 ----
const radios = [];
function ticks(id, key, options) {
  for (const [value, text] of options) {
    const label = el('label', '', { className: 'tick' });
    const input = el('input', '', { type: 'radio', name: key });
    input.onchange = () => {
      set({ [key]: value });
      if (key === 'meal') { undoStack = []; history = []; drawKinds(); load(); }
    };
    radios.push({ input, key, value });
    label.append(input, el('i', ''), text);
    $(id).append(label);
  }
}
function drawKinds() {
  $('avoid').replaceChildren(...KINDS[state.meal].map(kind => {
    const label = el('label', '', { className: 'tick' });
    const input = el('input', '', { type: 'checkbox', value: kind, checked: state.avoid.includes(kind) });
    input.setAttribute('aria-label', `不吃${kind}`);
    input.onchange = () => set({ avoid: input.checked ? [...state.avoid, kind] : state.avoid.filter(k => k !== kind) });
    label.append(input, el('i', ''), kind);
    return label;
  }));
}
function drawMoods() {
  $('moods').replaceChildren(...Object.entries(MOODS).map(([key, m]) => {
    const label = el('label', '', { className: 'tick' });
    const input = el('input', '', { type: 'checkbox', value: key });
    input.onchange = () => set({ moods: input.checked ? [...state.moods, key] : state.moods.filter(k => k !== key) });
    label.append(input, el('i', ''), m.label);
    return label;
  }));
}
function syncControls() {
  for (const input of $('moods').querySelectorAll('input')) input.checked = state.moods.includes(input.value);
  for (const { input, key, value } of radios) input.checked = state[key] === value;
  for (const input of $('avoid').querySelectorAll('input')) input.checked = state.avoid.includes(input.value);
  $('openOnly').checked = state.openOnly;
  drawChips();
}

// 收起來的條件變成小標籤，不打開也看得到現在選了什麼；放不下的寫成 +N。
function drawChips() {
  const on = [
    ...state.avoid.filter(k => KINDS[state.meal].includes(k)).map(k => `不吃${k}`),
    ...state.moods.map(k => MOODS[k].label),
    { 500: '500 公尺', 3000: '3 公里' }[state.radius],
    state.minRating && `${state.minRating.toFixed(1)} 以上`,
    state.maxPrice && { 1: '200 元以下', 2: '500 元以下' }[state.maxPrice],
    !state.openOnly && '含沒營業的',
  ].filter(Boolean), boxEl = $('condText');
  for (let n = on.length; n >= 0; n--) {
    boxEl.replaceChildren(...(on.length
      ? [...on.slice(0, n), ...(n < on.length ? [`+${on.length - n}`] : [])].map(t => el('span', t, { className: 'chip' }))
      : [el('span', '篩選：不限')]));
    if (n === 1 || boxEl.scrollWidth <= boxEl.clientWidth) break;
  }
  $('openCond').setAttribute('aria-label', `篩選：${on.join('、') || '不限'}`);
}
addEventListener('resize', drawChips);

async function load() {
  const id = ++request;
  const found = await findStores(place() || '目前位置', state.meal);
  if (id !== request) return;
  stores = found;
  refresh();
}

function refresh() {
  const o = conditions();
  pool = candidates(stores, o);
  const n = pool.length, loaded = stores.length > 0;
  $('count').textContent = !loaded ? '' : n ? `扭蛋機裡有 ${n} 家店` : '沒有符合條件的店，要放寬哪一項？';
  $('count').classList.toggle('sr', n > 0);
  // 只剩幾家時直接說，並給一條路去放寬（罩子空著是真的少，不塞假蛋）
  $('few').hidden = !loaded || n === 0 || n > 3;
  $('fewText').textContent = `只剩 ${n} 家`;
  $('draw').textContent = n ? `轉一顆（${n} 家）` : '轉一顆';
  const less = pool.filter(s => recently(s, state.eaten, Date.now())).length;
  $('odds').textContent = less ? `其中 ${less} 家的類型 7 天內吃過，機率減半` : '';
  $('draw').disabled = $('knob').disabled = !n || busy;
  $('empty').hidden = !loaded || n > 0;
  $('empty').replaceChildren(...(loaded && !n ? relaxations(stores, o) : []).map(r => {
    const { minute: _, ...patch } = r.patch;
    return el('button', `${r.label}（${r.count} 家）`, { onclick: () => { set(patch); $('draw').focus(); } });
  }));

  const limits = [
    round.nearer !== null && `${round.nearer} 公尺以上`,
    round.cheaper !== null && `${PRICES[round.cheaper]}${round.cheaper < 3 ? '和更貴' : ''}`,
    ...round.roundAvoid,
    round.removed.length && `${round.removed.length} 家店`,
  ].filter(Boolean);
  $('round').hidden = !limits.length;
  $('roundText').textContent = `這一輪不要：${limits.join('、')}`;
  $('openHistory').hidden = !history.length;
  $('openHistory').textContent = `抽過的（${history.length}）`;
  const prev = undoStack.at(-1);
  $('undoMain').hidden = $('undo').hidden = !prev;
  if (prev) $('undoMain').textContent = $('undo').textContent = `復原，回到${prev.current.name}`;
  const p = state.lastPick;
  $('lastPick').hidden = !p;
  if (p) $('lastPick').textContent = `上次決定：${p.store.name}（${new Date(p.time).getMonth() + 1}/${new Date(p.time).getDate()} ${MEALS[p.meal] ?? ''}）`;

  if (!busy) fillMachine(n); // 動畫中不要重畫
}

// ---- 結果 ----
function view(name) {
  for (const v of ['vDraw', 'vReason', 'vGo']) $(v).hidden = v !== name;
}
// 先載好食物圖，第一次抽到時才不會晚一步才出現。
addEventListener('load', () => { for (const [n] of Object.values(FOODS)) new Image().src = `assets/foods/${n}.webp`; });
// 蛋殼上方浮出這家店的食物；還沒做圖的類型維持空小碗。
function showFood(kind) {
  const food = FOODS[kind], img = $('rFood');
  $('shell').classList.toggle('fed', !!food);
  img.hidden = !food;
  if (food) { img.src = `assets/foods/${food[0]}.webp`; img.style.aspectRatio = `1 / ${food[1]}`; }
}
function syncWish() { $('wish').textContent = has('wish', current) ? '從想去清單拿掉' : '先存到想去清單'; }
function show(store, { note = '', mode = 'vDraw', from = place(), at = minute() } = {}) {
  current = store;
  where = from;
  syncWish();
  $('rName').textContent = store.name;
  $('rKind').textContent = store.kind;
  showFood(store.kind);
  $('rRating').textContent = store.custom ? '' : `★ ${store.rating.toFixed(1)}`;
  $('rReviews').textContent = store.custom ? '沒有評價資料' : `${store.reviews.toLocaleString()} 則評論（虛構）`;
  $('rDistance').textContent = store.custom ? '沒有資料' : `${store.distance} 公尺`;
  $('rPrice').textContent = priceText(store);
  const open = openState(store, at), hours = `${clock(store.open)} 到 ${clock(store.close)}`;
  $('rHours').textContent = { open: hours, closed: `${hours}，未營業`, unknown: '時間未確認' }[open];
  $('goWarn').textContent = { open: '', closed: '這個時間沒有營業。', unknown: '營業時間未確認，出發前先查一下。' }[open];
  const left = at === realMinute() ? closesIn(store, at) : null;
  $('closeIn').textContent = left !== null ? `還有 ${left >= 60 ? `${Math.floor(left / 60)} 小時 ` : ''}${left % 60 ? `${left % 60} 分` : ''}打烊` : open === 'open' ? `${clock(store.close)} 打烊` : '';
  if (left !== null && left <= 30) $('goWarn').textContent = '快打烊了，出發前先確認。';
  $('rMap').textContent = store.custom ? '在 Google 地圖找這家' : '在 Google 地圖找同類店';
  $('mapNote').textContent = store.custom ? '' : '店家是虛構的，所以只能開同類店搜尋。';
  $('rMap').href = mapsUrl(where, store);
  $('rNote').textContent = note;
  view(mode);
  if (!$('result').open) $('result').showModal();
  $('rName').focus();
}
const snapshot = () => ({ current, where, round: structuredClone(round), drawn: new Set(drawn), blocked: state.blocked, pins: state.pins });
const remember = store => { history = [store, ...history.filter(s => s.id !== store.id)]; };

async function pull() {
  if (busy) return;
  refresh();
  if (!pool.length) return;
  busy = true;
  $('draw').disabled = $('knob').disabled = true;
  wake();
  try {
    const onlyOne = pool.length === 1;
    const { store, newRound } = draw(pool, drawn, Math.random, weight);
    const short = drewOnce;
    const color = await dispense(short);
    $('result').style.setProperty('--shell', `url("assets/machine/low_${color}.webp")`);
    drewOnce = true;
    await crack(short);
    remember(store);
    show(store, { note: newRound ? (onlyOne ? '符合條件的只有這家。' : '每家都抽過一次了，從頭開始抽。') : '' });
    reveal(short);
  } finally {
    resetMachine();
    busy = false;
    refresh();
  }
}
function next(change) {
  undoStack.push(snapshot());
  change?.();
  $('result').close();
  refresh();
  if (pool.length) pull();
  else $('empty').querySelector('button')?.focus();
}
function undo() {
  const s = undoStack.pop();
  if (!s || busy) return;
  ({ round, drawn } = s);
  state.blocked = s.blocked;
  state.pins = s.pins;
  save();
  refresh();
  show(s.current, { from: s.where });
}
function endRound() {
  round = freshRound(); drawn = new Set(); undoStack = []; history = [];
  refresh();
}

$('reject').onclick = () => {
  const s = current;
  const out = extra => ({ ...round, removed: [...round.removed, s.id], ...extra });
  const options = [
    !s.custom && ['太遠', out({ nearer: s.distance })],
    s.price && ['太貴', out({ cheaper: s.price })],
    !s.custom && [`不想吃${s.kind}`, out({ roundAvoid: [...round.roundAvoid, s.kind] })],
    ['就是不要這家', out({})],
    ['以後都不要這家', out({}), () => block(s, where)],
  ].filter(Boolean);
  $('reasons').replaceChildren(...options.map(([text, after, extra]) => {
    const left = candidates(stores, { ...conditions(), ...after }).length;
    return el('button', `${text}（剩 ${left} 家）`, { onclick: () => next(() => { round = after; extra?.(); }) });
  }));
  view('vReason');
  $('reasons').querySelector('button').focus();
};
$('backReason').onclick = () => { view('vDraw'); $('reject').focus(); };
$('again').onclick = () => next();
$('undo').onclick = $('undoMain').onclick = undo;
function block(s, at = where) {
  add('blocked', s, at);
  drop('pins', s);
  save();
}
$('wish').onclick = () => { has('wish', current) ? drop('wish', current) : add('wish', current); save(); syncWish(); };
$('share').onclick = async () => {
  const text = `今天吃${current.name}${current.custom ? '' : `（${current.kind}，原型的虛構店家）`}`, url = $('rMap').href;
  try {
    if (navigator.share) { await navigator.share({ text, url }); return; }
    await navigator.clipboard.writeText(`${text}\n${url}`);
    $('rNote').textContent = '已複製，貼給朋友就可以。';
  } catch (e) {
    if (e.name !== 'AbortError') $('rNote').textContent = '沒有傳出去，請再試一次。';
  }
};
let decided = false, beforeEat = null;
$('eat').onclick = () => {
  beforeEat = { lastPick: state.lastPick, eaten: state.eaten };
  const now = Date.now();
  state.eaten = [...state.eaten.filter(e => now - e.time < 7 * 86400e3), { id: current.id, kind: current.kind, time: now }];
  state.lastPick = { store: current, where, meal: state.meal, time: Date.now(), at: minute() };
  save();
  decided = true;
  view('vGo');
  $('rNote').textContent = '';
  $('rName').focus();
  refresh();
};
$('change').onclick = () => {
  if (decided) { Object.assign(state, beforeEat); save(); refresh(); } // 沒真的去吃，不算吃過
  decided = false;
  // 從「上次決定」進來時，這家可能不在目前的地區或時段，直接回扭蛋機。
  if (history.some(s => s.id === current.id)) { view('vDraw'); $('rName').focus(); } else $('result').close();
};
$('done').onclick = () => $('result').close();
// 完成、Esc 或手機返回鍵都一樣：已決定就結束這一輪。
$('result').onclose = () => { if (decided) { decided = false; endRound(); } };
$('closeResult').onclick = () => $('result').close();
$('lastPick').onclick = () => {
  const p = state.lastPick;
  show(p.store, { mode: 'vGo', from: p.where, at: realMinute() });
};

// ---- 清單 ----
function openSheet(kind) {
  refresh();
  const isHistory = kind === 'history';
  const list = isHistory ? history : pool;
  $('listTitle').textContent = isHistory ? '抽過的店' : '扭蛋機裡的店';
  $('listNote').hidden = isHistory;
  $('items').replaceChildren(...list.map(store => {
    const li = el('li', ''), info = el('div', '');
    info.append(el('b', store.name), el('small', facts(store)));
    const btn = el('button', isHistory ? '看這家' : '拿掉', { className: isHistory ? 'link' : '' });
    btn.setAttribute('aria-label', btn.textContent + store.name);
    btn.onclick = isHistory
      ? () => { $('list').close(); show(store); }
      : () => {
        const off = round.removed.includes(store.id);
        round.removed = off ? round.removed.filter(x => x !== store.id) : [...round.removed, store.id];
        btn.textContent = off ? '拿掉' : '放回';
        btn.setAttribute('aria-label', btn.textContent + store.name);
        refresh();
      };
    const acts = el('div', '', { className: 'acts' });
    if (!isHistory && !store.custom) {
      const pin = el('button', '', { className: 'link' });
      const label = () => { pin.textContent = has('pins', store) ? '取消固定' : '固定'; pin.setAttribute('aria-label', pin.textContent + store.name); };
      pin.onclick = () => { has('pins', store) ? drop('pins', store) : add('pins', store, place()); save(); label(); refresh(); };
      label();
      acts.append(pin);
    }
    acts.append(btn);
    li.append(info, acts);
    return li;
  }));
  if (!$('list').open) $('list').showModal();
}
// ---- 我的店 ----
for (const [meal, text] of Object.entries(MEALS)) {
  const label = el('label', '', { className: 'tick' });
  label.append(el('input', '', { type: 'checkbox', value: meal }), el('i', ''), text);
  $('addMeals').append(label);
}
function openMine() {
  const section = (title, empty, rows) => {
    const ul = el('ul', '');
    ul.append(...rows.map(({ name, detail, acts }) => {
      const li = el('li', ''), info = el('div', ''), box = el('div', '', { className: 'acts' });
      info.append(el('b', name), el('small', detail));
      box.append(...acts.map(([text, fn]) => {
        const b = el('button', text, { className: 'link', onclick: fn });
        b.setAttribute('aria-label', text + name);
        return b;
      }));
      li.append(info, box);
      return li;
    }));
    return [el('h3', title), rows.length ? ul : el('p', empty, { className: 'fine' })];
  };
  const change = fn => () => { fn(); save(); refresh(); openMine(); $('closeMine').focus(); };
  const entry = key => text => state[key].map(({ store, where: at, meal }) => ({
    name: store.name, detail: `${at || '目前位置'}，${MEALS[meal] ?? ''}，${store.kind}`,
    acts: [
      ...(key === 'wish' ? [['看這家', () => { $('mine').close(); show(store, { from: at, at: realMinute() }); }]] : []),
      [text, change(() => drop(key, store))],
    ],
  }));
  $('mineLists').replaceChildren(
    ...section('自己加的', '還沒有，在上面輸入店名或菜名。', state.customs.map(c => ({
      name: c.name, detail: c.meals.map(m => MEALS[m]).join('、'),
      acts: [['刪除', change(() => { state.customs = state.customs.filter(x => x.id !== c.id); })]],
    }))),
    ...section('固定必抽', '在「看有哪些店」按固定，就一定留在扭蛋機裡。', entry('pins')('取消固定')),
    ...section('想去', '抽到但今天不吃的，可以先存起來。', entry('wish')('拿掉')),
    ...section('以後都不要', '目前沒有。', entry('blocked')('恢復')),
  );
  if (!$('mine').open) $('mine').showModal();
}
$('openMine').onclick = () => {
  for (const i of $('addMeals').querySelectorAll('input')) i.checked = i.value === state.meal;
  $('addNote').textContent = '';
  openMine();
};
$('closeMine').onclick = () => $('mine').close();
$('addForm').onsubmit = e => {
  e.preventDefault();
  const name = $('addName').value.trim();
  const meals = [...$('addMeals').querySelectorAll(':checked')].map(i => i.value);
  if (!name) { $('addNote').textContent = '請輸入店名或菜名。'; return; }
  if (!meals.length) { $('addNote').textContent = '至少選一個時段。'; return; }
  if (state.customs.some(c => c.name === name)) { $('addNote').textContent = `已經有${name}了。`; return; }
  state.customs = [...state.customs, { id: `custom-${Date.now()}`, custom: true, name, kind: '自訂', meals, price: null, hoursKnown: false }];
  $('addName').value = '';
  $('addNote').textContent = `已加進扭蛋機：${name}`;
  save(); refresh(); openMine();
};

// ---- 吃完回饋：決定 30 分鐘後再打開才問，同一次決定只問一次。----
function askBack() {
  const p = state.lastPick;
  $('ask').hidden = !(p && !p.asked && Date.now() - p.time >= 30 * 60e3);
  if (p) $('askText').textContent = `上次的${p.store.name}，吃完覺得怎麼樣？`;
}
for (const b of $('ask').querySelectorAll('button')) b.onclick = () => {
  const p = state.lastPick, s = p.store, a = b.dataset.answer;
  if (a !== 'skip') state.liked = state.liked.filter(id => id !== s.id);
  if (a === 'like') state.liked = [...state.liked, s.id];
  if (a === 'block') state.blocked = [...state.blocked.filter(x => x.store.id !== s.id), { store: s, where: p.where, meal: p.meal }];
  if (a === 'block') drop('pins', s);
  state.lastPick = { ...p, asked: true };
  save(); refresh(); askBack(); $('draw').focus();
};
document.addEventListener('visibilitychange', () => { if (!document.hidden && !$('result').open) askBack(); });

$('openCond').onclick = $('relax').onclick = () => $('cond').showModal();
$('closeCond').onclick = $('doneCond').onclick = () => $('cond').close();
$('openList').onclick = () => openSheet('pool');
$('openHistory').onclick = () => openSheet('history');
$('closeList').onclick = () => $('list').close();
$('clearRound').onclick = () => { round = freshRound(); refresh(); $('draw').focus(); };

// ---- 地區 ----
const fill = (select, list, value) => { select.replaceChildren(...list.map(t => new Option(t, t))); select.value = value; };
let locating = 0;
function manual() {
  locating++;
  state.here = false;
  $('areaNote').textContent = '';
  // 換地區後，上一區的抽籤結果不能復原。
  undoStack = []; history = [];
  save();
  load();
}
$('county').onchange = () => {
  state.county = $('county').value;
  state.district = DISTRICTS[state.county][0];
  fill($('district'), DISTRICTS[state.county], state.district);
  manual();
};
$('district').onchange = () => { state.district = $('district').value; manual(); };
$('locate').onclick = () => {
  const id = ++locating;
  const note = t => { if (id === locating) $('areaNote').textContent = t; };
  if (!navigator.geolocation) return note('這個瀏覽器不支援定位，請選縣市和區。');
  note('正在找你的位置…');
  navigator.geolocation.getCurrentPosition(
    () => {
      if (id !== locating) return;
      state.here = true; undoStack = []; history = [];
      note('使用目前位置附近的示範店家');
      load();
    },
    e => note(e.code === 1 ? '沒有定位權限，請選縣市和區。' : '找不到目前位置，請選縣市和區。'),
    { timeout: 10000, maximumAge: 300000 });
};

$('form').addEventListener('submit', e => e.preventDefault());
ticks('meals', 'meal', Object.entries(MEALS));
ticks('radii', 'radius', [[500, '500 公尺'], [1000, '1 公里'], [3000, '3 公里']]);
ticks('ratings', 'minRating', [[0, '不限'], [4, '4.0 以上'], [4.3, '4.3 以上']]);
ticks('prices', 'maxPrice', [[0, '不限'], [1, '200 以下'], [2, '500 以下']]);
$('openOnly').onchange = () => set({ openOnly: $('openOnly').checked });
fill($('county'), Object.keys(DISTRICTS), state.county);
fill($('district'), DISTRICTS[state.county], state.district);
$('draw').onclick = $('knob').onclick = () => { if (history.length) undoStack.push({ ...snapshot(), current: history[0] }); pull(); };
$('feel').checked = state.feel;
setFeel(state.feel);
$('feel').onchange = () => { state.feel = $('feel').checked; setFeel(state.feel); save(); };
drawKinds();
drawMoods();
syncControls();
askBack();
load();
steam();
