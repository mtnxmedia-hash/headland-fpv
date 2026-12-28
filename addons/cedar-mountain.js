// A real mountain road above Cedar City, Utah: 1:1 terrain from public USGS survey data, one way, downhill.
// Road line (c) OpenStreetMap contributors. The data file is models/cedar-terrain.js, made by tools/terrain.
if (window.HEADLAND_TERRAIN && HEADLAND_TERRAIN.cedar) {
  const D = HEADLAND_TERRAIN.cedar, raw = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)), N = D.cells, W = N + 1, SZ = D.size, C = SZ / N, ROAD = D.road, HALF = 4;
  let HT, CI, SEGS, TREES;
  const hex = D.pal.reduce((a, _, i) => i % 3 ? a : [...a, '#' + D.pal.slice(i, i + 3).map(v => v.toString(16).padStart(2, '0')).join('')], []);
  // unpack on first use, so nobody pays for this map until they open it
  const load = () => { if (HT) return; const d = new Int16Array(raw(D.h).buffer); HT = new Float32Array(W * W); for (let j = 0; j < W; j++) { let v = j ? Math.round(HT[(j - 1) * W] * 100) : 0; for (let i = 0; i < W; i++) { v += d[j * W + i]; HT[j * W + i] = v / 100; } } CI = raw(D.c); };
  const idx = (x, z) => Math.round((z + SZ / 2) / C) * W + Math.round((x + SZ / 2) / C);
  // distance to the road, and which side, from a grid of short road pieces
  const near = (x, z) => {
    if (!SEGS) { SEGS = new Map(); ROAD.forEach((p, i) => { if (i < ROAD.length - 1) for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) { const k = (Math.floor(p[0] / 16) + a) * 4096 + Math.floor(p[1] / 16) + b; (SEGS.get(k) || SEGS.set(k, []).get(k)).push(i); } }); }
    let m = 40; for (const i of SEGS.get(Math.floor(x / 16) * 4096 + Math.floor(z / 16)) || []) { const [a, b] = ROAD[i], [c, d] = ROAD[i + 1], u = c - a, v = d - b, t = Math.max(0, Math.min(1, ((x - a) * u + (z - b) * v) / (u * u + v * v))), q = Math.hypot(a + u * t - x, b + v * t - z); if (q < m) m = q; } return m;
  };
  const F = D.far, fh = F && new Int16Array(raw(F.h).buffer), fc = F && raw(F.c), fi = (x, z) => Math.round((z + F.size / 2) / F.size * F.cells) * (F.cells + 1) + Math.round((x + F.size / 2) / F.size * F.cells);
  HEADLAND.push({
    type: 'map', id: 'cedar', name: 'Cedar Mountain touge', desc: 'A real Utah mountain road, shaped from survey data. One run, top to bottom. Road map © OpenStreetMap contributors.', target: 'mesa', drive: { car: 'mesa', go: true }, width: HALF * 2, size: SZ, cells: N, pad: [-60, -48],
    fog: ['#c6d8e4', 240, 2300], sun: ['#fff0d6', 2.8], ambient: 1.0, sky: 'clear',
    height(x, z) { load(); return HT[idx(x, z)]; },
    color(x, z, y, slope, { noise }) {
      const d = near(x, z), n = noise(x * .35, z * .35); if (d < HALF + 1.6 + n * 1.6) return n > .5 ? '#83705a' : '#776552'; // dirt shoulder
      if (d < 16 && slope > .13) return n > .5 ? '#6f4a38' : '#644334'; // red cut banks
      return hex[CI[idx(x, z)]];
    },
    far: F && { size: F.size, cells: F.cells, height: (x, z) => fh[fi(x, z)] / 10, color: (x, z) => hex[fc[fi(x, z)]] },
    build(k) {
      const T = k.THREE, g = k.ground, n = ROAD.length, lin = c => new T.Color(c).convertSRGBToLinear(), P = {}, put = (p, x, z, a = 0, y = 0, s = 1) => (P[p] = P[p] || []).push([x, g(x, z) + y, z, a, s]);
      const side = (i, o) => { i = Math.max(1, Math.min(n - 2, i)); const a = ROAD[i - 1], b = ROAD[i + 1], h = Math.atan2(a[0] - b[0], a[1] - b[1]); return [ROAD[i][0] + Math.cos(h) * o, ROAD[i][1] - Math.sin(h) * o, h]; };
      const bend = i => { const d = side(i + 3, 0)[2] - side(i - 3, 0)[2]; return Math.atan2(Math.sin(d), Math.cos(d)); };
      // every tree stands where the photo shows forest
      const t = new Uint16Array(raw(D.t).buffer), kd = raw(D.k), pine = [], aspen = [], keep = k.simple ? 2 : 1, busy = [];
      const clear = (x, z, r) => busy.every(b => Math.hypot(b[0] - x, b[1] - z) > r + b[2]);
      // spectators stand on the outside of the bends, behind bales, where there is room
      let last = -99;
      for (let i = 14; i < n - 14; i++) {
        const b = bend(i); if (Math.abs(b) < .2 || i - last < 13) continue; last = i; const o = b > 0 ? 1 : -1; // K > 0 bends left, so outside is to the right
        const [x, z, h] = side(i, o * 9.6); if (near(x, z) < 8.6) continue; const f = h + (o > 0 ? Math.PI / 2 : -Math.PI / 2);
        put(i % 2 ? 'crowdA' : 'crowdB', x, z, f); busy.push([x, z, 5]);
        for (let q = -2; q <= 2; q++) { const [u, v, e] = side(i, o * 6.3), X = u - Math.sin(e) * q * 1.5, Z = v - Math.cos(e) * q * 1.5; if (near(X, Z) < 5.4) continue; put('bale', X, Z, e + Math.PI / 2); k.wall(.6, .6, 1.2, X, g(X, Z) + .3, Z, e); }
        const [mx, mz, mh] = side(i - 7, o * 6.6); if (near(mx, mz) > 5.6) { put('marshal', mx, mz, mh + Math.PI); busy.push([mx, mz, 1.5]); }
        const [sx, sz, sh] = side(i - 5, o * 5.8); if (near(sx, sz) > 5.2) { put('sign', sx, sz, sh + (o > 0 ? 0 : 0) + Math.PI); k.solidCylinder(sx, g(sx, sz), sz, .1, 2); }
      }
      // crews parked at the top and the bottom, and across the road where the run ends
      for (const [i, o, a] of [[4, 8, .2], [7, 8.3, .1], [10, 8, -.1], [5, -8.2, 0], [n - 5, 8.4, .1], [n - 8, 8.2, 0], [n - 7, -8.4, .1]]) { const [x, z, h] = side(i, o); put('truck', x, z, h + a); k.wall(2, 1.8, 5.8, x, g(x, z) + .9, z, h + a); busy.push([x, z, 4]); }
      for (const [i, e] of [[1, 13.5], [n - 2, -13.5]]) { const [x0, z0, h] = side(i, 0), at = (o, r) => [x0 + Math.sin(h) * r + Math.cos(h) * o, z0 + Math.cos(h) * r - Math.sin(h) * o], [x, z] = at(0, e); put('truck', x, z, h + 1.45); k.wall(2, 1.8, 5.8, x, g(x, z) + .9, z, h + 1.45); for (const q of [-3.8, 3.8]) { const [u, v] = at(q, e); put('bale', u, v, h); k.wall(1.2, .6, .6, u, g(u, v) + .3, v, h); } }
      { const [x, z, h] = side(12, 7.4); put('crowdA', x, z, h + Math.PI / 2); busy.push([x, z, 4]); const [u, v, w] = side(n - 11, 7.6); put('crowdB', u, v, w + Math.PI / 2); busy.push([u, v, 4]); }
      // start and finish: a line across the road and cones
      for (const s of [45, SEG() - 75]) { const i = Math.round(s / (SEG() / (n - 1))), [x, z, h] = side(i, 0); for (let q = -4; q < 4; q++) for (let r = 0; r < 2; r++) { const [u, v] = side(i, q + .5), X = u - Math.sin(h) * r * .5, Z = v - Math.cos(h) * r * .5; k.solidBox(1, .02, .5, X, g(X, Z) + .125, Z, (q + r) & 1 ? '#1b1f20' : '#f4efe4', h, false); } for (const q of [-4.6, 4.6]) { const [u, v] = side(i, q); (P.cone = P.cone || []).push([u, g(u, v), v, 0]); } }
      function SEG() { let L = 0; for (let i = 1; i < n; i++) L += Math.hypot(ROAD[i][0] - ROAD[i - 1][0], ROAD[i][1] - ROAD[i - 1][1]); return L; }
      // ranch fence along the open meadow, off the road
      for (let i = 44; i < 96; i += 1) { const [x, z, h] = side(i, -11); if (i % 1 == 0 && near(x, z) > 9.5 && clear(x, z, 3) && Math.abs(bend(i)) < .12) { const [u, v] = side(i + 1, -11), L = Math.hypot(u - x, v - z); if (L > 7 && L < 9.5) put('fence', x, z, Math.atan2(x - u, z - v) + Math.PI / 2, 0, L / 6); } }
      // boulders: loose rock at the foot of steep banks and lava blocks in the open
      for (let q = 0, c = 0; q < 6000 && c < (k.simple ? 120 : 420); q++) {
        const road = q % 3, i = k.rnd() * n | 0, o = (k.rnd() < .5 ? -1 : 1) * (6.4 + k.rnd() ** 2 * 34), [x, z] = road ? side(i, o) : [k.rnd() * 1000 - 500, k.rnd() * 1000 - 500], d = near(x, z), sl = Math.abs(g(x + 2, z) - g(x - 2, z)) + Math.abs(g(x, z + 2) - g(x, z - 2)); if (d < 6 || sl < (road ? 1.3 : 2.2) && k.rnd() < .9 || !clear(x, z, 1)) continue;
        const s = .25 + k.rnd() ** 3 * (d > 9 ? 1.7 : .5); put(['rockA', 'rockB', 'rockC'][q % 3], x, z, k.rnd() * 6.3, s * .12, s); if (s > .4) k.solidBall(x, g(x, z) + s * .1, z, s * .8); c++;
      }
      for (let i = 0; i < kd.length; i++) { const x = t[i * 2] / 18 - 1800, z = t[i * 2 + 1] / 18 - 1800, inn = Math.abs(x) < SZ / 2 - 1 && Math.abs(z) < SZ / 2 - 1; if (i % keep || Math.hypot(x + 60, z + 48) < 9 || inn && !clear(x, z, 1.4)) continue; const r = (i * .6180339) % 1, s = kd[i] ? .62 + r * .5 : .85 + r * r * 1.2; (kd[i] ? aspen : pine).push([x, g(x, z) - .1, z, inn ? s : s * 1.35]); if (inn) { k.solidCylinder(x, g(x, z), z, .2 * s + .06, 6 * s); } }
      const kinds = { pine: { list: pine, slim: .8, tone: 'spruce', cols: ['#d8e2dc', '#ffffff', '#c3d2cc', '#eef0dc'] }, aspen: { list: aspen, slim: 1.15, cols: ['#a9b25a', '#c2b04c', '#8fa353', '#d3a93f'] } };
      k.forest(kinds);
      const G = ['#8f9355', '#a89a5c', '#7a8a4c', '#b7a566'].map(lin), Y = lin('#c9a233'), O = lin('#8a9468');
      k.meadow((x, z, r) => { const d = near(x, z); if (d < HALF + .7 || Math.hypot(x + 60, z + 48) < 5) return 0; const m = k.noise(x * .07 + 9, z * .07), e = d < 9; if (r < (e ? .34 : .2)) return 0; if (r > .955 && m > .4) return [1.1 + (r - .955) * 14, Y, 1.5]; if (r > .92) return [1.15, O, 1.5]; return [(e ? .45 : .6) + m * .55, G[r * 40 & 3]]; });
      for (const p in P) if (!k.place(p == 'cone' ? 'park' : 'mountain', p, P[p])) for (const [x, y, z, a, s = 1] of P[p]) { if (/rock/.test(p)) k.ball(s * .9, '#85705f', x, y, z, { detail: 0, rough: 1 }); else if (/crowd|marshal/.test(p)) k.box(1.6, 1.6, .5, '#1f8a8c', x, y + .8, z, { rot: [0, a, 0] }); else if (p == 'truck') k.box(1.9, 1.5, 5.6, '#6d7f86', x, y + .9, z, { rot: [0, a, 0] }); else k.box(.5, .5, .5, '#cfae62', x, y + .25, z, { rot: [0, a, 0] }); }
    }
  });
  const rival = (id, name, body, paint, offset, grip, slip, line, road) => HEADLAND.push({
    type: 'vehicle', id, name, map: 'cedar', open: true, speed: 25, grip, slip, lean: -.07, offset, lap: 120, body, paint, road,
    path: ROAD.map((p, i) => { const a = ROAD[Math.max(0, i - 1)], b = ROAD[Math.min(ROAD.length - 1, i + 1)], h = Math.atan2(a[0] - b[0], a[1] - b[1]), w = line * Math.sin(i * .21); return [p[0] + Math.cos(h) * w, p[1] - Math.sin(h) * w]; }).filter((_, i, l) => i % 2 == 0 || i == l.length - 1),
    hit: [[0, .7, 1.1, 1], [0, .7, -1.1, 1]], trail: { color: '#ded8cf', size: 1.1, life: 1.5, rate: 26, up: 1, slip: true, at: [[.8, .25, 1.4], [-.8, .25, 1.4]] },
    build(k) {
      const w = [], H = k.model(k.body || body, { paint: k.tint || paint }) || k.model('car', { paint: k.tint || paint }), M = k.model('car', {});
      if (H) k.group.add(H.body); else k.box(1.8, .9, 4.4, k.tint || paint, 0, .7, 0);
      for (const x of [-.88, .88]) for (const z of [-1.4, 1.4]) { const g = new k.THREE.Group(); g.rotation.order = 'YXZ'; g.position.set(x, .34, z); g.front = z < 0; if (M) { const m = M.wheel.clone(); if (x < 0) m.rotation.y = Math.PI; g.add(m); } else k.cyl(.34, .34, .26, '#191c1d', 0, 0, 0, { rot: [0, 0, Math.PI / 2], parent: g }); k.group.add(g); w.push(g); }
      return { w };
    },
    update({ w }, s) { for (const g of w) { if (g.front) g.rotation.y = s.steer ?? -Math.max(-1, Math.min(1, s.turn / grip)) * .6; g.rotation.x -= s.speed * s.dt / .34; } }
  });
  rival('mesa', 'Mesa', 'car', '#e8792b', 0, 7.6, .85, 0, { width: HALF * 2, color: '#77726e', old: true });
  rival('spruce', 'Spruce', 'saloon', '#e9e4d8', 40, 7.2, .74, .8, null);
  rival('rusty', 'Rusty', 'muscle', '#7c2f2a', 80, 8.2, 1.0, -.8, null);
}
