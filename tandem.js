/* Tandem drift coaching: plain maths on recorded car positions, no guessing.
 A sample is [time, me, them, gap]; a car is [x, z, heading, slip, speed, road offset towards the outside, corner number or -1].
 Slip is the angle between where a car points and where it is going, in radians. Its sign says which way it is sideways. */
window.TANDEM = (() => {
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), deg = r => Math.round(Math.abs(r) * 57.3), kmh = v => Math.round(v * 3.6);
  const SIDE = .2; // sideways enough to call it a drift

  // distance between two car bodies, each treated as three circles along its length
  const gap = (a, b) => { let m = 1e9; for (const i of [-1.25, 0, 1.25]) for (const j of [-1.25, 0, 1.25]) m = Math.min(m, Math.hypot(a[0] - Math.sin(a[2]) * i - b[0] + Math.sin(b[2]) * j, a[1] - Math.cos(a[2]) * i - b[1] + Math.cos(b[2]) * j)); return Math.max(0, m - 1.9); };

  // every swing from one side to the other: when it left the old side and when it settled on the new one
  const switches = (S, who) => { const out = []; let side = 0, left = 0; for (const s of S) { const a = s[who][3]; if (Math.abs(a) < SIDE) continue; const n = Math.sign(a); if (side && n != side && s[0] - left < 2.5) out.push({ dir: n, t0: left, t1: s[0] }); side = n; left = s[0]; } return out; };
  // pair my swings with theirs. Positive means I was late
  const pairs = S => { const a = switches(S, 1), b = switches(S, 2); return b.map(t => { const m = a.filter(x => x.dir == t.dir && Math.abs(x.t0 - t.t0) < 2.2).sort((x, y) => Math.abs(x.t0 - t.t0) - Math.abs(y.t0 - t.t0))[0]; return m && { t: Math.max(m.t0, t.t0), start: m.t0 - t.t0, end: m.t1 - t.t1 }; }).filter(Boolean); };

  // running totals that describe how somebody drifts
  const stat = o => o || { n: 0, an: 0, ln: 0, sp: 0, tn: 0, tr: 0 };
  const feed = (st, c, t) => { const a = Math.abs(c[3]); if (a > SIDE) { const s = Math.sign(c[3]); if (st.side && s != st.side && t - st.left < 2.5) { st.tn++; st.tr += t - st.left; } st.side = s; st.left = t; } if (a < .15 || c[4] < 6) return; if (st.n > 2400) for (const k of ['n', 'an', 'ln', 'sp', 'tn', 'tr']) st[k] *= .5; st.n++; st.an += a; st.ln += c[5]; st.sp += c[4]; };
  const ready = st => st && st.n > 80;
  const shape = st => ({ angle: clamp(st.an / st.n / 1.05, .04, 1), line: clamp(.5 + st.ln / st.n / 9, .04, 1), commit: clamp((st.sp / st.n - 7) / 12, .04, 1), flow: st.tn ? clamp((1.9 - st.tr / st.tn) / 1.6, .04, 1) : .3 });
  const AX = ['line', 'angle', 'commit', 'flow'];
  const match = (a, b) => { let s = 0; for (const k of AX) s += (a[k] - b[k]) ** 2; return Math.round(100 * Math.exp(-(s / 4) / .045)); };
  const words = (me, th) => { const a = Math.round((th.an / th.n - me.an / me.n) * 57.3), v = kmh(th.sp / th.n - me.sp / me.n), l = th.ln / th.n - me.ln / me.n; return [Math.abs(a) < 4 ? 'same angle' : Math.abs(a) + '° ' + (a > 0 ? 'more angle' : 'less angle'), Math.abs(v) < 4 ? 'same pace' : Math.abs(v) + ' km/h ' + (v > 0 ? 'faster' : 'slower'), Math.abs(l) > .9 && (l > 0 ? 'runs wider' : 'runs tighter')].filter(Boolean).slice(0, 2).join(', '); };

  // spans where test(sample) holds for at least `min` seconds
  const spans = (S, test, min) => { const o = []; let a = null, b = null; for (const s of S) { if (test(s)) { if (!a) a = s; b = s; } else { if (a && b[0] - a[0] >= min) o.push([a[0], b[0]]); a = null; } } if (a && b[0] - a[0] >= min) o.push([a[0], b[0]]); return o; };
  const at = (S, t) => S[clamp(S.findIndex(s => s[0] >= t), 0, S.length - 1)] || S[S.length - 1];
  const mean = (L, f) => L.length ? L.reduce((s, x) => s + f(x), 0) / L.length : 0;

  const analyse = (S, role) => {
    const M = [], add = (t, k, title, text, good) => { if (!good && M.some(m => m.k == k && Math.abs(m.t - t) < 3.5)) return; M.push({ t, k, title, text, good: !!good }); }, chase = role == 'chase', sw = pairs(S), dr = S.filter(s => Math.abs(s[2][3]) > SIDE);
    const near = S.reduce((a, b) => b[3] < a[3] ? b : a, S[0]);
    for (const [a] of spans(S, s => s[3] < .05, 0)) if (!M.some(m => m.k == 'hit' && a - m.t < 2)) add(a, 'hit', 'Contact', 'You touched. Leave a door of space.');
    for (const [a] of spans(S, s => Math.abs(s[1][7]) > .5, .3)) add(a, 'off', 'Off the road', 'You ran out of road here.');
    let parts;
    if (chase) {
      for (const p of sw) { const d = Math.abs(p.start), late = p.start > 0; if (d > .25) { const e = at(S, p.t + .8), dv = kmh(e[1][4] - e[2][4]); add(p.t, late ? 'late' : 'early', late ? 'Late switch' : 'Early switch', `They swung ${d.toFixed(1)} s ${late ? 'before' : 'after'} you${Math.abs(dv) > 6 ? `, so you came in ${Math.abs(dv)} km/h ${dv > 0 ? 'faster' : 'slower'} than them` : ''}. ${late ? 'Start your swing when their car starts to straighten.' : 'Hold the angle a touch longer.'}`); } else add(p.t, 'sync', 'Switch on time', 'You swung together.', true); }
      for (const [a, b] of spans(S.filter(s => s[0] > 3), s => s[3] > 9, 1.5)) add(a, 'far', 'Dropped back', `${at(S, (a + b) / 2)[3].toFixed(0)} m behind for ${(b - a).toFixed(1)} s. Get back on the gas sooner.`);
      for (const [a, b] of spans(S, s => Math.abs(s[2][3]) > .35 && Math.abs(s[1][3]) < .14 && s[1][4] > 5, .6)) add(a, 'straight', 'You straightened up', `They were at ${deg(at(S, (a + b) / 2)[2][3])}°, you were gripping. Flick or pull the handbrake sooner.`);
      for (const [a, b] of spans(S, s => Math.abs(s[2][3]) > SIDE && Math.abs(s[1][3]) >= .14 && Math.abs(s[2][3]) - Math.abs(s[1][3]) > .26, 1)) { const m = at(S, (a + b) / 2); add(a, 'shallow', 'Not enough angle', `${deg(m[1][3])}° against their ${deg(m[2][3])}°. Steer into the slide and stay on the gas.`); }
      for (const [a, b] of spans(S, s => Math.abs(s[2][3]) > SIDE && s[1][6] >= 0 && s[1][5] - s[2][5] > 2.6, .8)) add(a, 'wide', 'Wide of their line', `${(mean(S.filter(s => s[0] >= a && s[0] <= b), s => s[1][5] - s[2][5])).toFixed(1)} m outside them. Slow down before the corner, not in it.`);
      if (near[3] < 3 && !M.some(m => m.k == 'hit')) add(near[0], 'tight', 'Closest moment', `${near[3].toFixed(1)} m between you.`, true);
      const px = g => g <= 2 ? 1 : g <= 4 ? .88 : g <= 7 ? .62 : g <= 12 ? .3 : 0;
      parts = { Closeness: mean(S, s => px(s[3])), 'Same angle': mean(dr, s => clamp(1 - (Math.max(0, Math.abs(Math.abs(s[1][3]) - Math.abs(s[2][3])) - .08)) / .55, 0, 1)), Switches: sw.length ? mean(sw, p => clamp(1 - (Math.abs(p.start) - .1) / .8, 0, 1)) : 0, 'Same line': mean(dr, s => clamp(1 - Math.max(0, Math.abs(s[1][5] - s[2][5]) - .6) / 4, 0, 1)) };
      const missed = switches(S, 2).length - sw.length; if (missed > 0) parts.Switches *= sw.length / (sw.length + missed); else if (!sw.length) delete parts.Switches; // nothing to switch on this stretch
    } else {
      const mine = S.filter(s => s[1][6] >= 0);
      for (const [a, b] of spans(S, s => s[1][6] >= 0 && Math.abs(s[1][3]) < .14, .8)) add(a, 'straight', 'You straightened up', `Gripping for ${(b - a).toFixed(1)} s mid-corner. The car behind has nothing to match.`);
      for (let i = 16; i < S.length; i++) if (S[i - 16][1][4] - S[i][1][4] > 6 && S[i][3] < 6 && !M.some(m => m.k == 'check' && S[i][0] - m.t < 3)) add(S[i][0], 'check', 'You checked up', `You lost ${kmh(S[i - 16][1][4] - S[i][1][4])} km/h with them ${S[i][3].toFixed(1)} m behind. Brake earlier and smoother.`);
      const my = switches(S, 1); for (const p of my) if (p.t1 - p.t0 > 1.4) add(p.t0, 'slow', 'Slow switch', `${(p.t1 - p.t0).toFixed(1)} s from side to side. Lift, flick, then back on the gas.`); else if (p.t1 - p.t0 < .7) add(p.t0, 'sync', 'Quick switch', `${(p.t1 - p.t0).toFixed(1)} s from side to side.`, true);
      parts = { Angle: mean(mine, s => clamp(Math.abs(s[1][3]) / .7, 0, 1)), 'Steady pace': clamp(1 - M.filter(m => m.k == 'check').length * .25, 0, 1), Switches: my.length ? mean(my, p => clamp((1.9 - (p.t1 - p.t0)) / 1.3, 0, 1)) : 0, 'On the road': clamp(1 - M.filter(m => m.k == 'off').length * .3, 0, 1) };
      if (!my.length) delete parts.Switches;
    }
    M.sort((a, b) => a.t - b.t);
    const WT = { Closeness: .4, 'Same angle': .25, Switches: .2, 'Same line': .15, Angle: .4, 'Steady pace': .2, 'On the road': .15 }, ks = Object.keys(parts), raw = ks.reduce((s, k) => s + parts[k] * WT[k], 0) / ks.reduce((s, k) => s + WT[k], 0), hits = M.filter(m => m.k == 'hit').length;
    const TIP = { late: n => `You were late on ${n} switch${n > 1 ? 'es' : ''}. Go when they go.`, early: n => `You were early on ${n} switch${n > 1 ? 'es' : ''}. Wait for their car to move first.`, far: n => `You dropped back ${n} time${n > 1 ? 's' : ''}. Stay on the gas through the exit.`, shallow: () => { const l = dr.filter(s => Math.abs(s[1][3]) > .1); return `They carried about ${Math.max(1, Math.round(mean(l, s => Math.abs(s[2][3]) - Math.abs(s[1][3])) * 57.3))}° more angle than you.`; }, straight: n => `You straightened up ${n} time${n > 1 ? 's' : ''}. Keep the car sideways.`, wide: n => `You ran wide of ${chase ? 'their' : 'the'} line ${n} time${n > 1 ? 's' : ''}. Set your speed earlier.`, off: n => `You left the road ${n} time${n > 1 ? 's' : ''}.`, hit: n => `You made contact ${n} time${n > 1 ? 's' : ''}.`, check: n => `You braked hard in front of them ${n} time${n > 1 ? 's' : ''}.`, slow: n => `${n} switch${n > 1 ? 'es were' : ' was'} slow. Commit to the flick.` };
    const by = {}; for (const m of M) if (!m.good) by[m.k] = (by[m.k] || 0) + 1;
    const tips = Object.entries(by).sort((a, b) => b[1] - a[1]).slice(0, 2).map(([k, n]) => TIP[k](n));
    return { role, score: Math.round(clamp(raw - hits * .06, 0, 1) * 100), parts, marks: M, tips: tips.length ? tips : ['Clean run. Try it closer.'], closest: near[3], time: S[S.length - 1][0] - S[0][0] };
  };
  return { gap, switches, pairs, stat, feed, ready, shape, match, words, analyse, AX, deg, kmh };
})();
