// 聲音和震動：預設關閉。聲音全部用程式合成，沒有音檔。
let on = false, ctx = null;
export function setFeel(value) { on = value; if (on) wake(); }
// 瀏覽器規定要在使用者點擊時才能啟動聲音。
export function wake() {
  if (!on) return;
  try {
    ctx ??= new (window.AudioContext ?? window.webkitAudioContext)();
    if (ctx.state === 'suspended') ctx.resume();
  } catch { ctx = null; }
}
function tone(at, from, to, length, volume, type) {
  const t = ctx.currentTime + at, o = ctx.createOscillator(), g = ctx.createGain();
  o.type = type;
  o.frequency.setValueAtTime(from, t);
  o.frequency.exponentialRampToValueAtTime(to, t + length);
  g.gain.setValueAtTime(volume, t);
  g.gain.exponentialRampToValueAtTime(0.0001, t + length);
  o.connect(g).connect(ctx.destination);
  o.start(t);
  o.stop(t + length);
}
function feel(sound, pattern) {
  if (!on) return;
  try { navigator.vibrate?.(pattern); } catch { /* 不支援就算了 */ }
  if (ctx?.state === 'running') sound();
}
// 喀啦：把手轉動
export const clack = ms => feel(() => {
  const n = Math.max(2, Math.round(ms / 90));
  for (let i = 0; i < n; i++) tone((i * ms) / n / 1000, i % 2 ? 420 : 560, 180, 0.04, 0.12, 'square');
}, ms > 300 ? [18, 70, 18, 70, 18] : [15]);
// 啵：蛋打開
export const pop = () => feel(() => { tone(0, 260, 900, 0.09, 0.25, 'sine'); tone(0.07, 1200, 700, 0.12, 0.08, 'triangle'); }, [30]);
// 咚：蛋掉下來
export const thud = () => feel(() => tone(0, 170, 60, 0.13, 0.3, 'sine'), [22]);
