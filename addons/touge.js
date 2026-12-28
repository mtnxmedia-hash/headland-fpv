// Canyon touge: a mountain switchback road with two drift cars running it in tandem.
{
  // [x, z, road height]. Up the switchbacks, over the top, back down the long side.
  const ROAD = [
    [-150, 150, 8], [-60, 165, 9], [40, 158, 12], [120, 140, 16], [150, 112, 20], [122, 88, 24], [50, 92, 29], [-30, 98, 34], [-98, 90, 39], [-122, 62, 43], [-96, 38, 47],
    [-20, 42, 52], [60, 38, 57], [122, 30, 62], [140, 4, 65], [112, -18, 69], [40, -14, 74], [-30, -20, 79], [-62, -46, 82], [-30, -72, 85], [40, -74, 88], [96, -92, 88],
    [90, -136, 84], [20, -150, 78], [-70, -146, 70], [-150, -124, 60], [-196, -70, 48], [-206, 0, 34], [-200, 70, 21], [-186, 124, 12]
  ];
  // the same smooth curve the cars follow, sampled once so the mountain can be shaped to it
  const curve = new THREE.CatmullRomCurve3(ROAD.map(p => new THREE.Vector3(p[0], 0, p[1])), true, 'centripetal');
  const hs = new THREE.CatmullRomCurve3(ROAD.map(p => new THREE.Vector3(p[0], p[2], p[1])), true, 'centripetal');
  const S = hs.getPoints(1100).slice(0, -1);
  // height blends every nearby stretch of road, weighted hard towards the closest
  const near = (x, z) => { let w = 0, h = 0, m = 1e9; for (const p of S) { const d = (p.x - x) ** 2 + (p.z - z) ** 2; if (d < m) m = d; const q = 1 / (d * d + 4); w += q; h += q * p.y; } return [Math.sqrt(m), h / w]; };
  const cache = new Map(), look = (x, z) => { const k = x + ',' + z; let v = cache.get(k); if (!v) cache.set(k, v = near(x, z)); return v; };
  HEADLAND.push({
    type: 'map', id: 'touge', name: 'Canyon touge', desc: 'Mountain switchbacks. Drive them, or chase the drift cars.', target: 'lead', drive: { car: 'lead' },
    fog: ['#f0b48c', 140, 620], sun: ['#ffc48c', 3.2], ambient: 1.05,
    height(x, z, { fbm, smooth }) {
      const [d, h] = look(x, z), wild = smooth(9, 60, d), rim = smooth(215, 400, Math.hypot(x, z));
      return h + wild * (fbm(x * .022 + 5, z * .022) - .42) * 34 + rim * fbm(x * .01, z * .01 + 3) * 90;
    },
    color(x, z, y, slope, { noise }) {
      const n = noise(x * .06, z * .06);
      if (slope > .2) return ['#b4613f', '#a35338', '#c47750', '#8f4a36'][Math.floor(y / 5 + n) & 3]; // banded red rock
      return n > .55 ? '#9a9552' : n > .3 ? '#b99a5b' : '#c4a067';
    },
    build(k) {
      const n = S.length, T = k.THREE, up = new T.Vector3(0, 1, 0);
      const side = (i, o) => { const a = S[(i + n - 1) % n], b = S[(i + 1) % n], h = Math.atan2(a.x - b.x, a.z - b.z); return [S[i].x + Math.cos(h) * o, S[i].z - Math.sin(h) * o, h]; };
      const bend = i => { const h = j => side((j + n) % n, 0)[2], d = h(i + 8) - h(i - 8); return Math.atan2(Math.sin(d), Math.cos(d)); };
      // guard rail on the outside, red and white kerb blocks on the inside of tight bends
      for (let i = 0; i < n; i += 4) {
        const b = bend(i), out = b > 0 ? 6.4 : -6.4;
        if (Math.abs(b) > .16) {
          const [x, z, h] = side(i, out); k.solidBox(.16, .42, 5, x, k.ground(x, z) + .85, z, '#d5dadb', h); k.solidBox(.14, .8, .14, x, k.ground(x, z) + .4, z, '#8d979a', h);
          const [u, v, g] = side(i, -out * .8); k.solidBox(.5, .16, 2.4, u, k.ground(u, v) + .1, v, i % 8 ? '#f7f1e6' : '#e03c3c', g, false);
        }
        if (i % 8 == 0) { const [x, z, h] = side(i, 0); k.solidBox(.16, .03, 1.8, x, k.ground(x, z) + .13, z, '#f2c14b', h, false); }
      }
      // start and summit banners, tyre stacks, spectators on the hairpins
      for (const [i, c] of [[6, '#ff3d6e'], [Math.round(n * .68), '#1f8a8c']]) { const [x, z, h] = side(i, 0), y = k.ground(x, z); for (const o of [-6.6, 6.6]) { const [a, b] = side(i, o); k.solidBox(.35, 6.6, .35, a, y + 3.2, b, '#f7f1e6', h); } k.solidBox(13.6, 1.3, .3, x, y + 6.2, z, c, h); }
      const cols = ['#ff3d6e', '#1f8a8c', '#f7c948', '#4a6fb5', '#f7f1e6', '#e07b39'];
      for (let i = 0, last = -99; i < n; i++) if (Math.abs(bend(i)) > .62 && i - last > 45) {
        last = i; const o = bend(i) > 0 ? 1 : -1;
        for (let j = 0; j < 14; j++) { const [x, z, h] = side((i + (j - 7) * 2 + n) % n, o * (9.5 + (j % 3) * 1.1)), y = k.ground(x, z); if (look(x, z)[0] < 7.5) continue; k.solidBox(.42, 1.05, .3, x, y + .95, z, cols[j % 6], h); k.solidBox(.34, .6, .24, x, y + .3, z, '#2c3338', h, false); k.solidBox(.26, .28, .26, x, y + 1.62, z, j % 2 ? '#c98f6b' : '#8a5a3e', h, false); }
        for (let j = -2; j < 3; j++) { const [x, z] = side((i + j * 2 + n) % n, o * 7.6), y = k.ground(x, z); if (look(x, z)[0] > 6) k.solidCylinder(x, y, z, .5, 1), k.cyl(.5, .5, 1, '#22282a', x, y + .5, z, { sides: 10 }); }
      }
      // pines and boulders, kept off the road
      const tr = [], q = new T.Quaternion(), M = new T.Matrix4(); let g = 0;
      while (tr.length < 420 && g++ < 5000) { const x = k.rnd() * 760 - 380, z = k.rnd() * 760 - 380, d = near(x, z)[0]; if (d < 13 || k.noise(x * .02, z * .02) < .4 || Math.hypot(x, z - 28) < 12) continue; tr.push([x, k.ground(x, z), z, .8 + k.rnd() * .9]); }
      const inst = (geo, c, y, sx, sy) => { const m = new T.InstancedMesh(geo, new T.MeshStandardMaterial({ color: new T.Color(c).convertSRGBToLinear(), roughness: 1, flatShading: true }), tr.length); tr.forEach((t, i) => m.setMatrixAt(i, M.compose(new T.Vector3(t[0], t[1] + y * t[3], t[2]), q.setFromAxisAngle(up, t[0]), new T.Vector3(sx * t[3], sy * t[3], sx * t[3])))); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; k.group.add(m); };
      if (!k.plant || !k.plant('pine', tr.map(t => [t[0], t[1], t[2], t[3] * .9]), ['#ffffff', '#dfe8d4', '#cfe0d2'])) {
      inst(new T.CylinderGeometry(.18, .28, 1, 6), '#5e4433', 1.2, 1, 3); inst(new T.ConeGeometry(1, 1, 7), '#33604a', 3, 1.9, 3.4); inst(new T.ConeGeometry(1, 1, 7), '#3f7355', 5, 1.3, 3);
      }
      for (const [x, y, z, s] of tr) { k.solidCylinder(x, y, z, .25 * s, 6.4 * s); k.solidBall(x, y + 3 * s, z, 1.2 * s); }
      for (let i = 0; i < 90; i++) { const x = k.rnd() * 640 - 320, z = k.rnd() * 640 - 320, r = .6 + k.rnd() ** 2 * 3.4; if (near(x, z)[0] < 11 + r || Math.hypot(x, z - 28) < 12) continue; const y = k.ground(x, z) + r * .25; k.ball(r, '#a8583c', x, y, z, { detail: 0, rough: 1, rot: [x, z, 0] }); k.solidBall(x, y, z, r * .9); }
    }
  });
  const car = (id, name, offset, paint, trim) => HEADLAND.push({
    type: 'vehicle', id, name, map: 'touge', speed: 20, grip: 8.5, slip: .8, lean: -.08, offset,
    road: offset ? null : { width: 10.5, color: '#4d4849', lines: true },
    path: ROAD.map(p => [p[0], p[1]]),
    hit: [[0, .7, 1.1, 1], [0, .7, -1.1, 1]],
    trail: { color: '#f6efe8', size: 1.1, life: 1.4, rate: 26, up: 1, slip: true, at: [[.8, .25, 1.4], [-.8, .25, 1.4]] },
    build(k) {
      const w = [], body = k.tint || paint;
      const H = k.model && k.model('car', { paint: body }); // the detailed Blender car, if the models loaded
      if (H) {
        k.group.add(H.body);
        for (const x of [-.88, .88]) for (const z of [-1.4, 1.4]) { const g = new k.THREE.Group(), m = H.wheel.clone(); g.rotation.order = 'YXZ'; g.position.set(x, .34, z); g.front = z < 0; if (x < 0) m.rotation.y = Math.PI; g.add(m); k.group.add(g); w.push(g); }
        return { w };
      }
      k.box(1.84, .46, 4.4, body, 0, .54, 0); k.box(1.66, .14, 1.5, body, 0, .82, -1.35); k.box(1.66, .12, .8, body, 0, .84, 1.7);
      k.box(1.48, .46, 1.7, '#161c1e', 0, 1.04, .3); k.box(1.36, .08, 1.2, body, 0, 1.29, .35);
      for (const x of [-.97, .97]) for (const z of [-1.4, 1.4]) k.box(.16, .36, 1, trim, x, .62, z);
      k.box(2, .06, .5, trim, 0, .22, -2.2); k.box(1.9, .06, .42, trim, 0, 1.42, 2.1); for (const x of [-.6, .6]) k.box(.06, .56, .1, '#161c1e', x, 1.14, 2.1);
      k.box(1.86, .12, 2.2, trim, 0, .56, 0);
      for (const x of [-.62, .62]) { k.box(.4, .13, .06, '#fff3c9', x, .66, -2.21, { glow: 1.2 }); k.cyl(.11, .11, .06, '#ff2b2b', x, .66, 2.21, { rot: [Math.PI / 2, 0, 0], glow: 1.4 }); }
      for (const x of [-.88, .88]) for (const z of [-1.4, 1.4]) { const g = new k.THREE.Group(); g.rotation.order = 'YXZ'; g.position.set(x, .34, z); g.front = z < 0; k.group.add(g); k.cyl(.34, .34, .28, '#17191a', 0, 0, 0, { rot: [0, 0, Math.PI / 2], parent: g }); k.cyl(.22, .22, .3, '#e9e2d3', 0, 0, 0, { rot: [0, 0, Math.PI / 2], sides: 5, parent: g }); w.push(g); }
      return { w };
    },
    update({ w }, s) { for (const g of w) { if (g.front) g.rotation.y = s.steer ?? -Math.max(-1, Math.min(1, s.turn / 8.5)) * .6; g.rotation.x -= s.speed * s.dt / .34; } }
  });
  car('lead', 'Lead car', 0, '#f7f1e6', '#22282a');
  car('follow', 'Chase car', .55, '#2b3f8f', '#f7c948');
}
