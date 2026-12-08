import { clack, thud, pop } from './feel.js';
import { RATIO, PARTS, SPOT } from './parts.js';

const COLORS = ['yolk', 'tomato', 'green', 'pink', 'blue'];
const src = name => `assets/machine/${name}.webp`;
// 罩子裡最多畫 14 顆，實際家數以文字為準。
export const MAX_BALLS = 14;
const $ = id => document.getElementById(id);
const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const run = (node, frames, duration, easing = 'ease-out', more = {}) =>
  node.animate(frames, { duration, easing, fill: 'forwards', ...more }).finished;
// 動畫被 resetMachine 取消時，finished 會 reject，不等它的地方要吞掉
const loose = (...args) => { run(...args).catch(() => {}); };

// ---- 組機器 ----
const box = (node, [l, t, w, h]) => { Object.assign(node.style, { left: `${l}%`, top: `${t}%`, width: `${w}%`, height: `${h}%` }); return node; };
const pic = (name, cls = '') => Object.assign(new Image(), { src: src(name), alt: '', className: cls, draggable: false });
const layer = name => Object.assign(box(pic(name, 'part'), PARTS[name]), { id: `p-${name}` });
const machine = $('machine'), balls = Object.assign(document.createElement('div'), { className: 'part' });
const hole = box(Object.assign(document.createElement('div'), { className: 'part hole' }), SPOT.hole);
const capsule = pic('egg_yolk'), knobArt = layer('knob');
const lights = [0, 1, 2].map(k => layer(`glow${k}`));
// 煙團：[左右偏移, 往上, 大小]，單位是一顆標準煙團
const puffs = [[0, 0, 1], [-.36, .95, .5], [.06, 1.5, .72], [.28, 2.5, .48], [.06, 3.4, .34]].map(([x, y, s], i) => {
  const d = SPOT.puff * s, p = pic(`puff${i % 3}`, 'part');
  return box(p, [SPOT.steam[0] + x * SPOT.puff - d / 2, SPOT.steam[1] - (y + .5) * SPOT.puff * RATIO - d * RATIO / 2, d, d * RATIO]);
});
machine.style.aspectRatio = RATIO;
hole.append(capsule);
machine.prepend(layer('body'), balls, layer('glass'), hole, layer('front'), knobArt, ...puffs, ...lights);
box($('knob'), PARTS.knob);
// 大蛋的圖等首頁載完再抓，免得第一次打開時空白
addEventListener('load', () => COLORS.forEach(c => { for (const n of ['egg_', 'low_']) new Image().src = src(n + c); }));

// 家數越少蛋越大，罩子才不會空：[最多幾家, 一排幾顆, 排法]
const [gx, gy, gw, gh] = SPOT.inside;
const SIZES = [[5, 3, [[0, 3], [.5, 2]]], [9, 4, [[0, 4], [.5, 3], [1, 2]]], [MAX_BALLS, 5, [[0, 5], [.5, 4], [0, 5]]]];
export function fillMachine(count) {
  const [, per, rows] = SIZES.find(([max]) => count <= max) ?? SIZES.at(-1), D = gw / per;
  // 1、2 家時底部那排置中，不靠左
  const spots = count <= 2 ? Array.from({ length: count }, (_, i) => [gx + gw / 2 + (i - count / 2) * D, gy + gh - D * RATIO]) : rows.flatMap(([shift, n], row) => Array.from({ length: n }, (_, i) =>
    [gx + (i + shift) * D, gy + gh - (row * .86 + 1) * D * RATIO]));
  balls.replaceChildren(...spots.slice(0, Math.min(count, MAX_BALLS)).map(([x, y], i) => {
    const color = COLORS[(i * 3 + (i >> 2)) % COLORS.length], b = box(pic(`egg_${color}`, 'part'), [x - D * .08, y - D * RATIO * .16, D * 1.16, D * 1.16 * RATIO]);
    b.dataset.color = color;
    b.style.rotate = `${(i * 47) % 70 - 35}deg`;
    return b;
  }));
}

// 煙飄 4 秒就停，停的時候維持原本的樣子。
export function steam() {
  if (calm()) return;
  puffs.forEach((p, i) => loose(p, [
    { transform: 'none', opacity: 1 }, { transform: `translate(${i % 2 ? -18 : 18}%, -120%) scale(.75)`, opacity: 0, offset: .7 },
    { transform: 'translateY(40%) scale(.6)', opacity: 0, offset: .71 }, { transform: 'none', opacity: 1 }],
  2000, 'ease-in-out', { iterations: 2, fill: 'none' }));
}
// 燈三組輪流亮：一輪 0.5 秒，每組每秒亮 2 次，不超過每秒 3 次。
function chase(rounds) {
  lights.forEach((l, k) => loose(l, [0, 1, 2, 3].map(n => ({ opacity: n % 3 === k ? 1 : .08, offset: n / 3, easing: 'steps(1, end)' })),
    500, 'linear', { iterations: rounds, fill: 'none' }));
}

// 轉把手 → 掉蛋 → 蛋移到畫面中央。回傳這顆蛋的顏色；顏色隨機，不透露店家。
export async function dispense(short) {
  const all = [...balls.children];
  const ball = all[Math.floor(Math.random() * all.length)];
  const color = ball?.dataset.color ?? COLORS[0];
  if (calm()) return color;
  const [turn, fall, grow] = short ? [170, 130, 110] : [620, 420, 400];
  clack(turn);
  chase(short ? 1 : 3);
  if (!short) steam();
  all.forEach((b, k) => loose(b, [0, -10, 3, -6, 0].map((y, n) => ({ transform: `translate(${n % 2 ? (k % 2 ? 5 : -5) : 0}%,${y}%)` })), turn));
  await run(knobArt, [{ transform: 'rotate(0)' }, { transform: 'rotate(360deg)' }], turn, 'ease-in-out');
  if (ball) ball.style.visibility = 'hidden';
  capsule.src = src(`egg_${color}`);
  $('eggWhole').src = capsule.src;
  $('eggLow').src = src(`low_${color}`);
  thud();
  await run(capsule, [
    { opacity: 1, transform: 'translateY(-110%)' }, { opacity: 1, transform: 'none', offset: .6 },
    { opacity: 1, transform: 'translateY(-16%)', offset: .8 }, { opacity: 1, transform: 'none' }], fall);
  // 從取物口飛到畫面中央
  const from = capsule.getBoundingClientRect(), egg = $('egg');
  egg.hidden = false;
  egg.className = 'egg';
  const to = egg.offsetWidth;
  const start = `translate(${from.left + from.width / 2 - innerWidth / 2}px,${from.top + from.height / 2 - innerHeight / 2}px) scale(${from.width / to})`;
  capsule.getAnimations().forEach(a => a.cancel());
  await run(egg, short
    ? [{ transform: start }, { transform: 'scale(1)' }]
    : [{ transform: start }, { transform: 'scale(1)', offset: .6 }, { transform: 'rotate(-9deg)', offset: .75 }, { transform: 'rotate(9deg)', offset: .9 }, { transform: 'none' }], grow);
  return color;
}
// 蛋打開：上半往上彈、下半往下掉。
export async function crack(short) {
  pop();
  if (calm()) return;
  const t = short ? 110 : 260;
  $('egg').className = 'egg open';
  await Promise.all([
    run($('eggTop'), [{ transform: 'none' }, { transform: 'translate(22%,-62%) rotate(28deg)', opacity: 0 }], t),
    run($('eggLow'), [{ transform: 'none' }, { transform: 'translateY(30%)', opacity: 0 }], t),
  ]);
}
// 結果頁從蛋裡彈出來。
export function reveal(short) {
  if (calm()) return;
  $('result').animate([{ transform: 'scale(.45)', opacity: 0 }, { transform: 'scale(1.03)', opacity: 1, offset: .7 }, { transform: 'none', opacity: 1 }],
    { duration: short ? 110 : 280, easing: 'ease-out' });
  // 食物從小碗裡往上浮，最後稍微彈一下
  const food = $('rFood');
  if (!food.hidden) food.animate([{ transform: 'translateY(45%) scale(.55)', opacity: 0 }, { transform: 'translateY(-5%) scale(1.04)', opacity: 1, offset: .75 }, { transform: 'none', opacity: 1 }],
    { duration: short ? 150 : 300, delay: short ? 0 : 140, easing: 'ease-out', fill: 'backwards' });
}
export function resetMachine() {
  $('egg').hidden = true;
  for (const n of [$('egg'), $('eggTop'), $('eggLow'), capsule, knobArt]) n.getAnimations().forEach(a => a.cancel());
}
