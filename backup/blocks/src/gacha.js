import { clack, thud, pop } from './feel.js';
const NS = 'http://www.w3.org/2000/svg';
const COLORS = ['#f2b632', '#d8432f', '#2f7d6b', '#e98aa0', '#4d7fc4'];
// 最多畫 12 顆，實際家數以文字為準。
export const MAX_BALLS = 12;
const SPOTS = Array.from({ length: MAX_BALLS }, (_, i) => {
  const row = Math.floor(i / 4);
  return [110 + (i % 4) * 40 + (row % 2 ? -8 : 0), 138 - row * 33];
});
const $ = id => document.getElementById(id);
const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const run = (node, frames, duration, easing = 'ease-out') =>
  node.animate(frames, { duration, easing, fill: 'forwards' }).finished;

export function fillMachine(count) {
  $('balls').replaceChildren(...SPOTS.slice(0, Math.min(count, MAX_BALLS)).map(([cx, cy], i) => {
    const g = document.createElementNS(NS, 'g');
    g.dataset.color = COLORS[(i * 3) % COLORS.length];
    g.innerHTML = `<circle cx="${cx}" cy="${cy}" r="19" fill="${g.dataset.color}"/><path d="M${cx - 19} ${cy}A19 19 0 0 1 ${cx + 19} ${cy}Z" fill="#fff" opacity=".55"/>`;
    return g;
  }));
}

// 轉把手 → 掉蛋 → 蛋移到畫面中央。回傳這顆蛋的顏色；顏色隨機，不透露店家。
export async function dispense(short) {
  const balls = [...$('balls').children];
  const ball = balls[Math.floor(Math.random() * balls.length)];
  const color = ball?.dataset.color ?? COLORS[0];
  if (calm()) return color;
  const [turn, fall, grow] = short ? [170, 130, 110] : [620, 420, 400];
  clack(turn);
  for (const [k, b] of balls.entries()) {
    run(b, [0, -12, 4, -7, 0].map((y, n) => ({ transform: `translate(${n % 2 ? (k % 2 ? 6 : -6) : 0}px,${y}px)` })), turn);
  }
  await run($('knobArt'), [{ transform: 'rotate(0)' }, { transform: 'rotate(360deg)' }], turn, 'ease-in-out');
  if (ball) ball.style.visibility = 'hidden';
  for (const id of ['capsule', 'egg']) $(id).style.setProperty('--egg', color);
  thud();
  const drop = run($('capsule'), [
    { opacity: 1, transform: 'translateY(-56px)' }, { opacity: 1, transform: 'none', offset: .6 },
    { opacity: 1, transform: 'translateY(-12px)', offset: .8 }, { opacity: 1, transform: 'none' }], fall);
  await drop;
  // 從取物口飛到畫面中央
  const from = $('capsule').getBoundingClientRect();
  const x = from.left + from.width / 2 - innerWidth / 2, y = from.top + from.height / 2 - innerHeight / 2;
  $('capsule').getAnimations().forEach(a => a.cancel());
  const start = `translate(${x}px,${y}px) scale(.25)`;
  $('egg').hidden = false;
  await run($('egg'), short
    ? [{ transform: start }, { transform: 'scale(1)' }]
    : [{ transform: start }, { transform: 'scale(1)', offset: .6 }, { transform: 'rotate(-9deg)', offset: .75 }, { transform: 'rotate(9deg)', offset: .9 }, { transform: 'none' }], grow);
  return color;
}
// 蛋打開：結果頁從蛋裡彈出來。
export function crack(short) {
  $('egg').hidden = true;
  $('egg').getAnimations().forEach(a => a.cancel());
  pop();
  if (calm()) return;
  $('result').animate([{ transform: 'scale(.45)', opacity: 0 }, { transform: 'scale(1.03)', opacity: 1, offset: .7 }, { transform: 'none', opacity: 1 }],
    { duration: short ? 110 : 280, easing: 'ease-out' });
}
export function resetMachine() {
  $('egg').hidden = true;
  for (const id of ['egg', 'capsule', 'knobArt']) $(id).getAnimations().forEach(a => a.cancel());
}
