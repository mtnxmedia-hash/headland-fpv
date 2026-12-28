// Builds the Assetto Corsa track from a scene exported by export-scene.js.
//   node tools/assetto-corsa/build.mjs scene.json assetto-corsa
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib';
const [, , SCENE, OUT] = process.argv, d = JSON.parse(fs.readFileSync(SCENE)), ID = 'headland_touge';
const dir = path.join(OUT, 'content', 'tracks', ID);
const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), lerp = (a, b, t) => a + (b - a) * t;
let seed = 11; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;

/* ---------- PNG ---------- */
const crcT = Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ n >>> 1 : n >>> 1; return n >>> 0; });
const crc = b => { let c = ~0 >>> 0; for (const x of b) c = crcT[(c ^ x) & 255] ^ c >>> 8; return ~c >>> 0; };
const chunk = (t, b) => { const o = Buffer.alloc(12 + b.length); o.writeUInt32BE(b.length, 0); o.write(t, 4, 'latin1'); b.copy(o, 8); o.writeUInt32BE(crc(o.subarray(4, 8 + b.length)), 8 + b.length); return o; };
const png = (w, h, px) => { // px(x, y) gives [r, g, b, a]
  const raw = Buffer.alloc((w * 4 + 1) * h); let i = 0;
  for (let y = 0; y < h; y++) { raw[i++] = 0; for (let x = 0; x < w; x++) { const c = px(x, y); for (let k = 0; k < 4; k++) raw[i++] = clamp(Math.round(c[k] ?? 255), 0, 255); } }
  const H = Buffer.alloc(13); H.writeUInt32BE(w, 0); H.writeUInt32BE(h, 4); H[8] = 8; H[9] = 6;
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', H), chunk('IDAT', zlib.deflateSync(raw, { level: 9 })), chunk('IEND', Buffer.alloc(0))]);
};
const srgb = v => 255 * (v <= .0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - .055);

/* ---------- ground and road ---------- */
const N = d.n, SZ = d.size, CELL = SZ / N, W = N + 1, H0 = d.heights, H = Float64Array.from(H0);
const sample = (h, x, z) => { const u = (x + SZ / 2) / CELL, v = (z + SZ / 2) / CELL, i = clamp(Math.floor(u), 0, N - 1), j = clamp(Math.floor(v), 0, N - 1), f = u - i, g = v - j, k = j * W + i, a = h[k], b = h[k + 1], c = h[k + W], e = h[k + W + 1]; return f + g <= 1 ? a + (b - a) * f + (c - a) * g : e + (c - e) * (1 - f) + (b - e) * (1 - g); };
const R = d.road, n = R.p.length, HALF = R.width / 2, at = (a, i) => a[((i % n) + n) % n];
const side = (i, o) => { const p = at(R.p, i), y = at(R.yaw, i); return [p[0] + Math.cos(y) * o, p[2] - Math.sin(y) * o]; };
// The game's ground is made of 4 m triangles. A racing sim would feel every edge, so smooth the road along its length.
const mean = R.p.map((_, i) => [-4, -2, 0, 2, 4].reduce((s, o) => s + sample(H0, ...side(i, o)), 0) / 5);
const roadY = mean.map((_, i) => { let s = 0, w = 0; for (let k = -10; k <= 10; k++) { const g = Math.exp(-k * k / 32); s += at(mean, i + k) * g; w += g; } return s / w + .14; });
const nearest = (x, z) => { let b = 0, m = 1e9; for (let i = 0; i < n; i++) { const p = R.p[i], q = (p[0] - x) ** 2 + (p[2] - z) ** 2; if (q < m) { m = q; b = i; } } return [b, Math.sqrt(m)]; };
// keep the terrain just under the road
for (let j = 0; j <= N; j++) for (let i = 0; i <= N; i++) { const [k, q] = nearest(i * CELL - SZ / 2, j * CELL - SZ / 2); if (q < HALF + CELL * 1.5) H[j * W + i] = Math.min(H[j * W + i], roadY[k] - .2); }

/* ---------- meshes ---------- */
const nodes = [];
// v: [x, y, z, u, v] per vertex; idx optional. Smooth normals when indexed, flat when not.
const mesh = (name, mat, v, idx, o = {}) => {
  const m = v.length / 5; if (!m) return; if (m > 65000) throw new Error(name + ' has too many vertices: ' + m);
  idx ||= Array.from({ length: m }, (_, i) => i); const N3 = new Float64Array(m * 3);
  for (let t = 0; t < idx.length; t += 3) { const [a, b, c] = [idx[t] * 5, idx[t + 1] * 5, idx[t + 2] * 5], e = [0, 1, 2].map(k => v[b + k] - v[a + k]), f = [0, 1, 2].map(k => v[c + k] - v[a + k]), q = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]]; for (const s of [a, b, c]) for (let k = 0; k < 3; k++) N3[s / 5 * 3 + k] += q[k]; }
  nodes.push({ name, mat, v, idx, N3, ...o });
};
const flat = (name, mat, v, o) => { let part = 0; for (let i = 0; i < v.length; i += 5 * 60000) mesh(name + (v.length > 3e5 ? '_' + part++ : ''), mat, v.slice(i, i + 5 * 60000), null, o); };

{ // terrain in tiles so the game only draws what is in view
  const T = 44; for (let tj = 0; tj < N; tj += T) for (let ti = 0; ti < N; ti += T) {
    const v = [], ix = [], w = T + 1; let far = true;
    for (let j = tj; j <= tj + T; j++) for (let i = ti; i <= ti + T; i++) { const x = i * CELL - SZ / 2, z = j * CELL - SZ / 2; if (Math.hypot(x, z) < 430) far = false; v.push(x, H[j * W + i], z, i / N, j / N); }
    if (far) continue;
    for (let j = 0; j < T; j++) for (let i = 0; i < T; i++) { const a = j * w + i, b = a + w; ix.push(a, b, a + 1, b, b + 1, a + 1); }
    mesh(`1SAND_ground_${ti / T}_${tj / T}`, 'terrain', v, ix);
  }
}
{ // road in stretches of 60 m, then the dirt shoulder either side
  const step = 40; for (let s = 0; s < n; s += step) {
    const e = Math.min(n, s + step), strip = (name, mat, cols, uv) => { const v = [], ix = [], c = cols.length; for (let i = s; i <= e; i++) cols.forEach((q, k) => { const [x, z] = side(i, q.o); v.push(x, q.y(i, x, z), z, ...uv(i, k, x, z)); }); for (let i = 0; i < e - s; i++) for (let k = 0; k < c - 1; k++) { const a = i * c + k, b = a + c; ix.push(a, a + 1, b, a + 1, b + 1, b); } mesh(name, mat, v, ix); };
    const y = i => at(roadY, i), out = (i, x, z) => Math.min(sample(H, x, z) - .03, y(i) - .05), mapUV = (i, k, x, z) => [(x + SZ / 2) / SZ, (z + SZ / 2) / SZ];
    strip(`1ROAD_${s / step}`, 'road', [-1, -.5, 0, .5, 1].map(f => ({ o: f * HALF, y })), (i, k) => [k / 4, i * R.len / n / 10.6]);
    strip(`1SAND_shoulderA_${s / step}`, 'terrain', [{ o: -HALF - 3.5, y: out }, { o: -HALF, y: i => y(i) - .01 }], mapUV);
    strip(`1SAND_shoulderB_${s / step}`, 'terrain', [{ o: HALF, y: i => y(i) - .01 }, { o: HALF + 3.5, y: out }], mapUV);
  }
}
// scenery, coloured from a small palette picture
const pal = [...new Set(d.meshes.map(m => m.color))], PU = c => [(pal.indexOf(c) % 8 + .5) / 8, (Math.floor(pal.indexOf(c) / 8) + .5) / 8];
{
  const tiles = new Map(), LINE = '#f2c14b';
  for (const m of d.meshes) {
    if (m.color == LINE) continue; // centre line is painted into the road picture instead
    const k = Math.floor((m.p[0] + 450) / 180) + '_' + Math.floor((m.p[2] + 450) / 180), t = tiles.get(k) || tiles.set(k, []).get(k), uv = PU(m.color);
    for (let i = 0; i < m.p.length; i += 3) t.push(m.p[i], m.p[i + 1], m.p[i + 2], ...uv);
  }
  for (const [k, v] of tiles) flat('scenery_' + k, 'props', v);
}
{ // simple invisible walls for what the game treats as solid, near the road
  const v = [], quad = (a, b, c, e) => { for (const p of [a, b, c, a, c, e]) v.push(...p, 0, 0); };
  for (const c of d.solids) {
    if (nearest(c.p[0], c.p[2])[1] > 32) continue; let ring, lo, hi;
    if (c.t == 'b') { const [x, y, z, w] = c.q, yaw = 2 * Math.atan2(y, w), cs = Math.cos(yaw), sn = Math.sin(yaw), [a, b, e] = c.h; if (Math.abs(x) + Math.abs(z) > .05) continue; lo = c.p[1] - b; hi = c.p[1] + b; ring = [[-a, -e], [-a, e], [a, e], [a, -e]].map(([p, q]) => [c.p[0] + p * cs + q * sn, c.p[2] - p * sn + q * cs]); if (lo > sample(H, c.p[0], c.p[2]) + 2.5) continue; }
    else { const r = c.r; ring = Array.from({ length: 6 }, (_, i) => { const a = -i * Math.PI / 3; return [c.p[0] + Math.cos(a) * r, c.p[2] + Math.sin(a) * r]; }); lo = c.t == 'c' ? c.y0 - 1 : c.p[1] - r; hi = c.t == 'c' ? Math.min(c.y1, c.y0 + 4) : c.p[1] + r; if (lo > sample(H, c.p[0], c.p[2]) + 2.5) continue; }
    ring.forEach((p, i) => { const q = ring[(i + 1) % ring.length]; quad([p[0], lo, p[1]], [q[0], lo, q[1]], [q[0], hi, q[1]], [p[0], hi, p[1]]); });
  }
  flat('1WALL_solid', 'props', v, { hidden: true });
}

/* ---------- pictures ---------- */
const tex = {};
const grain = Float32Array.from({ length: 65536 }, () => rnd() - .5), gr = (x, y) => grain[(y & 255) * 256 + (x & 255)];
const C = d.terrain, TS = 1024;
tex['terrain.png'] = png(TS, TS, (x, y) => { const u = clamp((x + .5) / TS * N, 0, N - .001), v = clamp((y + .5) / TS * N, 0, N - .001), i = u | 0, j = v | 0, f = u - i, g = v - j, q = 1 + gr(x, y) * .16; return [0, 1, 2].map(k => srgb(clamp(lerp(lerp(C[(j * W + i) * 3 + k], C[(j * W + i + 1) * 3 + k], f), lerp(C[((j + 1) * W + i) * 3 + k], C[((j + 1) * W + i + 1) * 3 + k], f), g) * q, 0, 1))).concat(255); });
tex['road.png'] = png(512, 512, (x, y) => { const u = x / 512, a = 74 + gr(x, y) * 26 + gr(x >> 3, y >> 3) * 10, worn = 9 * (Math.exp(-(((u - .3) / .06) ** 2)) + Math.exp(-(((u - .7) / .06) ** 2))); if (Math.abs(u - .5) < .009 && y % 256 < 110) return [222, 176, 66]; if (Math.abs(Math.abs(u - .5) - .465) < .007) return [214, 210, 200]; const g = a - worn; return [g * 1.02, g, g * .99]; });
tex['props.png'] = png(256, 256, (x, y) => { const c = pal[(y >> 5) * 8 + (x >> 5)] || '#888888'; return [1, 3, 5].map(k => parseInt(c.slice(k, k + 2), 16)); });

/* ---------- kn5 ----------
 Layout: magic, version, textures, materials, then a tree of nodes. Matrices are stored with the position in the last four numbers. */
const parts = [], raw = b => parts.push(b), u32 = v => { const b = Buffer.alloc(4); b.writeUInt32LE(v); raw(b); }, f32 = (...a) => { const b = Buffer.alloc(a.length * 4); a.forEach((v, i) => b.writeFloatLE(v, i * 4)); raw(b); }, u8 = v => raw(Buffer.from([v])), str = s => { const b = Buffer.from(s); u32(b.length); raw(b); };
raw(Buffer.from('sc6969')); u32(5);
u32(Object.keys(tex).length); for (const [k, b] of Object.entries(tex)) { u32(1); str(k); u32(b.length); raw(b); }
const MAT = [['terrain', { ksAmbient: .42, ksDiffuse: .4, ksSpecular: 0, ksSpecularEXP: 5 }], ['road', { ksAmbient: .4, ksDiffuse: .38, ksSpecular: .08, ksSpecularEXP: 12 }], ['props', { ksAmbient: .42, ksDiffuse: .42, ksSpecular: .05, ksSpecularEXP: 15 }]];
u32(MAT.length);
for (const [m, P] of MAT) { str(m); str('ksPerPixel'); u8(0); u8(0); u32(0); const e = Object.entries({ ...P, ksEmissive: 0, ksAlphaRef: 0 }); u32(e.length); for (const [k, v] of e) { str(k); f32(v, 0, 0, 0, 0, 0, 0, 0, 0, 0); } u32(1); str('txDiffuse'); u32(0); str(m + '.png'); }
// empties: x axis, y up, z pointing the way the car faces, then position
const spots = [], spot = (name, i, o, up) => { const [x, z] = side(i, o), y = at(R.yaw, i), fx = -Math.sin(y), fz = -Math.cos(y); spots.push([name, [fz, 0, -fx, 0, 0, 1, 0, 0, fx, 0, fz, 0, x, at(roadY, i) + up, z, 1]]); };
const START = 0; for (let k = 0; k < 8; k++) { spot('AC_START_' + k, START - 5 - k * 5, k % 2 ? 2.4 : -2.4, .6); spot('AC_PIT_' + k, START - 50 - k * 6, k % 2 ? 2.4 : -2.4, .6); }
spot('AC_HOTLAP_START_0', START - 45, 0, .6);
// side(): negative offsets are to the driver's left
for (const [k, f] of [[0, 0], [1, .34], [2, .67]]) { const i = START + Math.round(n * f); spot(`AC_TIME_${k}_L`, i, -HALF - 1, .5); spot(`AC_TIME_${k}_R`, i, HALF + 1, .5); }
const ID4 = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1], base = (name, kids, m) => { u32(1); str(name); u32(kids); u8(1); f32(...m); };
base(ID, nodes.length + spots.length, ID4);
for (const [k, m] of spots) base(k, 0, m);
for (const m of nodes) {
  const c = m.v.length / 5; u32(2); str(m.name); u32(0); u8(1); u8(m.hidden ? 0 : 1); u8(m.hidden ? 0 : 1); u8(0); u32(c);
  const b = Buffer.alloc(c * 44), lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
  for (let i = 0; i < c; i++) {
    const p = m.v.slice(i * 5, i * 5 + 5), q = [...m.N3.slice(i * 3, i * 3 + 3)], l = Math.hypot(...q) || 1, N = q.map(x => x / l); if (!q.some(Boolean)) N[1] = 1;
    let t = [1 - N[0] * N[0], -N[0] * N[1], -N[0] * N[2]]; if (Math.hypot(...t) < .01) t = [0, 0, 1]; const tl = Math.hypot(...t);
    [...p.slice(0, 3), ...N, p[3], p[4], ...t.map(x => x / tl)].forEach((v, k) => b.writeFloatLE(v, i * 44 + k * 4)); for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], p[k]); hi[k] = Math.max(hi[k], p[k]); }
  }
  raw(b); u32(m.idx.length); const ib = Buffer.alloc(m.idx.length * 2); m.idx.forEach((v, i) => ib.writeUInt16LE(v, i * 2)); raw(ib);
  u32(MAT.findIndex(q => q[0] == m.mat)); u32(0); f32(0, 0); f32(...lo.map((v, k) => (v + hi[k]) / 2), Math.hypot(...lo.map((v, k) => (hi[k] - v) / 2))); u8(m.hidden ? 0 : 1);
}
fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(path.join(dir, 'data'), { recursive: true }); fs.mkdirSync(path.join(dir, 'ui'), { recursive: true });
fs.writeFileSync(path.join(dir, ID + '.kn5'), Buffer.concat(parts));

/* ---------- settings ---------- */
const surf = (i, key, fr, o = {}) => `[SURFACE_${i}]\nKEY=${key}\nFRICTION=${fr}\nDAMPING=${o.damp || 0}\nWAV=${o.wav || ''}\nWAV_PITCH=${o.wav ? 1.3 : 0}\nFF_EFFECT=${o.ff || 'NULL'}\nDIRT_ADDITIVE=${o.dirt || 0}\nIS_VALID_TRACK=${o.ok ?? 1}\nIS_PITLANE=0\nBLACK_FLAG_TIME=0\nSIN_HEIGHT=${o.sh || 0}\nSIN_LENGTH=${o.sl || 0}\nVIBRATION_GAIN=${o.vg || 0}\nVIBRATION_LENGTH=${o.vl || 0}\n`;
fs.writeFileSync(path.join(dir, 'data', 'surfaces.ini'), [surf(0, 'ROAD', .98), surf(1, 'SAND', .7, { damp: .05, wav: 'sand.wav', ok: 0, dirt: 1, sh: .02, sl: .5, vg: .2, vl: .6 })].join('\n').replace(/\n/g, '\r\n'));
const xs = R.p.map(p => p[0]), zs = R.p.map(p => p[2]), M = 20, x0 = Math.min(...xs) - M, z0 = Math.min(...zs) - M, mw = Math.ceil(Math.max(...xs) + M - x0), mh = Math.ceil(Math.max(...zs) + M - z0);
const outline = (w, h, sc, ox, oz, r) => png(w, h, (x, y) => { const q = nearest(x / sc + ox, y / sc + oz)[1]; return [255, 255, 255, 255 * clamp(r - q + .5, 0, 1)]; });
fs.writeFileSync(path.join(dir, 'map.png'), outline(mw, mh, 1, x0, z0, 3.5));
fs.writeFileSync(path.join(dir, 'data', 'map.ini'), `[PARAMETERS]\r\nWIDTH=${mw}\r\nHEIGHT=${mh}\r\nMARGIN=${M}\r\nSCALE_FACTOR=1\r\nX_OFFSET=${(-x0).toFixed(3)}\r\nZ_OFFSET=${(-z0).toFixed(3)}\r\nDRAWING_SIZE=10\r\n`);
fs.writeFileSync(path.join(dir, 'ui', 'outline.png'), outline(mw, mh, 1, x0, z0, 4));
fs.writeFileSync(path.join(dir, 'ui', 'ui_track.json'), JSON.stringify({ name: 'Headland Canyon Touge', description: 'The mountain road from Headland FPV. Drive it here while a friend films you from a drone.', tags: ['touge', 'drift', 'hillclimb'], geotags: [], country: '', city: '', length: String(Math.round(R.len)), width: String(R.width), pitboxes: '8', run: 'clockwise', author: 'Headland FPV contributors', version: '1.0', url: 'https://mtnxmedia-hash.github.io/headland-fpv/' }, null, 2));
const slopes = roadY.map((y, i) => Math.abs(at(roadY, i + 1) - y) / (R.len / n)), kink = roadY.map((y, i) => Math.abs(at(roadY, i + 1) - 2 * y + at(roadY, i - 1)));
console.log(JSON.stringify({ meshes: nodes.length, tris: nodes.reduce((a, m) => a + m.idx.length / 3, 0), MB: +(parts.reduce((a, b) => a + b.length, 0) / 1e6).toFixed(1), maxSlope: +Math.max(...slopes).toFixed(3), maxBump: +Math.max(...kink).toFixed(3), roadVsGame: +Math.max(...roadY.map((y, i) => Math.abs(y - .14 - sample(H0, R.p[i][0], R.p[i][2])))).toFixed(2) }));
