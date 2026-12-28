// Quarry drift park: a purpose-built tandem circuit in an old stone quarry, with three rival drivers who each drift their own way.
{
  const ROAD = [[-92, 66], [-40, 76], [24, 74], [78, 64], [108, 34], [100, -4], [66, -20], [34, -2], [2, -6], [-10, -36], [14, -62], [10, -96], [-30, -108], [-62, -84], [-56, -48], [-46, -14], [-72, 6], [-104, -2], [-128, 28]];
  const cu = new THREE.CatmullRomCurve3(ROAD.map(p => new THREE.Vector3(p[0], 0, p[1])), true, 'centripetal'); cu.arcLengthDivisions = 1200;
  const n = 526, S = cu.getSpacedPoints(n).slice(0, n), at = i => S[(i % n + n) % n];
  const H = S.map((_, i) => Math.atan2(at(i - 1).x - at(i + 1).x, at(i - 1).z - at(i + 1).z)), wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
  const K = S.map((_, i) => { let k = 0; for (let j = -4; j <= 4; j++) k += wrap(H[(i + j + 3 + n) % n] - H[(i + j - 3 + n) % n]) / 9; return k / 9; }); // above zero bends left
  const near = (x, z, st = 1) => { let m = 1e9; for (let i = 0; i < n; i += st) { const d = (S[i].x - x) ** 2 + (S[i].z - z) ** 2; if (d < m) m = d; } return Math.sqrt(m); };
  const side = (i, o) => { const p = at(i), h = H[(i % n + n) % n]; return [p.x + Math.cos(h) * o, p.z - Math.sin(h) * o, h]; };
  const rim = (x, z, fbm) => Math.hypot((x + 10) / 1.12, z + 14) + (fbm(x * .013 + 3, z * .013) - .5) * 46;
  HEADLAND.push({
    type: 'map', id: 'park', name: 'Quarry drift park', desc: 'Tandem drifting. Chase a rival, then watch the run back.', target: 'juno', drive: { car: 'juno', go: true }, width: 13,
    fog: ['#eeb08c', 170, 700], sun: ['#ffc890', 3.2], ambient: 1.1,
    // a flat quarry floor with rock benches stepping up all round it
    height(x, z, { fbm, smooth }) { const r = rim(x, z, fbm); let h = 12; for (let i = 0; i < 7; i++) h += smooth(150 + i * 21, 156 + i * 21, r) * (8 + i * .7); return h + smooth(150, 160, r) * (fbm(x * .06, z * .06) - .5) * 3 + smooth(330, 440, r) * fbm(x * .012, z * .012) * 60; },
    color(x, z, y, slope, { noise, fbm }) {
      if (slope > .2) return ['#b8694a', '#a85a40', '#c98560', '#94503a'][Math.floor(y / 3.2 + noise(x * .05, z * .05)) & 3];
      if (y > 14) return noise(x * .07, z * .07) > .5 ? '#c09a68' : '#a98a5c';
      const d = near(x, z, 3); return d < 15 ? '#857b72' : fbm(x * .03, z * .03) > .52 ? '#b99467' : '#c5a274';
    },
    build(k) {
      const g = k.ground, P = {}, put = (part, x, z, yaw = 0, y = 0) => (P[part] || (P[part] = [])).push([x, g(x, z) + y, z, yaw]), free = (x, z, r) => near(x, z) > r;
      // concrete barriers round the outside of every corner, tyre stacks at the tight ones
      for (let i = 0; i < n; i += 3) { const b = K[i]; if (Math.abs(b) < .011) continue; const [x, z, h] = side(i, Math.sign(b) * 10.4); if (!free(x, z, 9.6)) continue; put('barrier', x, z, h + Math.PI / 2); k.wall(.55, 1.1, 4.1, x, g(x, z) + .5, z, h); if (Math.abs(b) > .034 && i % 2) { const [u, v] = side(i, Math.sign(b) * 9.2); if (free(u, v, 8.6)) { put('tyres', u, v); k.solidCylinder(u, g(u, v), v, .36, .9); } } }
      // a clipping marker at the middle of each corner, cones marking the outside zones
      for (let i = 0; i < n; i++) { let top = Math.abs(K[i]) > .02; for (let j = -14; top && j <= 14; j++) if (Math.abs(K[(i + j + n) % n]) > Math.abs(K[i])) top = false; if (!top) continue; const s = Math.sign(K[i]), [x, z, h] = side(i, -s * 7.3); put('clip', x, z, h + Math.PI / 2); for (const j of [-12, -9, 9, 12]) { const [u, v] = side(i + j, s * 7.4); put('cone', u, v); } }
      // start gantry over the bottom straight
      { const i = 34, [x, z, h] = side(i, 0); put('gantry', x, z, h); for (const o of [-9, 9]) { const [u, v] = side(i, o); k.wall(.7, 7.4, 1.3, u, g(u, v) + 3.7, v, h); } }
      // two grandstands, the judges' tower, floodlights and freight containers
      for (const [x, z, a] of [[14, 95, 0], [44, 97, -.12], [38, -70, Math.PI / 2]].slice(0, k.simple ? 1 : 3)) { put('stand', x, z, a); const c = Math.cos(a), s = Math.sin(a), q = 3.6; k.wall(26, 6, 8, x + s * q, g(x, z) + 2.6, z + c * q, a); }
      put('tower', 58, 22, -.6); k.wall(5, 8, 4, 58, g(58, 22) + 4, 22, -.6);
      for (const [x, z] of [[-70, 92], [92, 84], [128, 0], [52, -46], [-88, -100], [-92, -40], [-22, 12]]) if (free(x, z, 10)) { put('light', x, z, Math.atan2(x + 10, z + 10)); k.solidCylinder(x, g(x, z), z, .35, 20); }
      for (const [x, z, a, y] of [[-30, 40, .2, 0], [-30.4, 42.9, .16, 0], [-30.2, 41.4, .5, 2.6], [-98, 40, 1.3, 0], [-94, 38, 1.2, 0], [70, -62, .4, 0], [71, -58, .7, 0], [70.6, -60, .1, 2.6]]) if (free(x, z, 11)) { put('container', x, z, a, y); k.wall(6.1, 2.6, 2.5, x, g(x, z) + y + 1.3, z, a); }
      for (const part in P) if (!k.place('park', part, P[part])) for (const [x, y, z, a] of P[part]) k.box(1, 1, 1, '#ff3d6e', x, y + .5, z, { rot: [0, a, 0] });
      const tr = []; let q = 0; while (tr.length < 130 && q++ < 3000) { const x = k.rnd() * 560 - 280, z = k.rnd() * 560 - 280, y = g(x, z); if (y < 16 || Math.abs(g(x + 3, z) - y) + Math.abs(g(x, z + 3) - y) > 1.2) continue; tr.push([x, y, z, .7 + k.rnd() * .7]); }
      if (!k.plant('pine', tr, ['#ffffff', '#dfe8d4', '#cfe0d2'])) for (const [x, y, z, s] of tr) k.cyl(0, 1.7 * s, 6 * s, '#33604a', x, y + 3.4 * s, z, { sides: 7 });
      for (const [x, y, z, s] of tr) k.solidCylinder(x, y, z, .25 * s, 6 * s);
    }
  });
  // line: metres towards the outside of each corner. The whole field laps in the same time so they stay spread out
  const rival = (id, name, body, paint, offset, grip, slip, line, road) => HEADLAND.push({
    type: 'vehicle', id, name, map: 'park', speed: 21, grip, slip, lean: -.07, offset, lap: 55, body, paint, road,
    path: line ? S.filter((_, i) => i % 9 == 0).map((_, j) => { const [x, z] = side(j * 9, Math.max(-1, Math.min(1, K[j * 9] / .02)) * line); return [x, z]; }) : ROAD,
    hit: [[0, .7, 1.1, 1], [0, .7, -1.1, 1]], trail: { color: '#e4ddd6', size: 1, life: 1.5, rate: 24, up: 1, slip: true, at: [[.8, .25, 1.4], [-.8, .25, 1.4]] },
    build(k) {
      const w = [], H = k.model(k.body || body, { paint: k.tint || paint }) || k.model('car', { paint: k.tint || paint }), W = k.model('car', {});
      if (H) k.group.add(H.body); else k.box(1.8, .9, 4.4, k.tint || paint, 0, .7, 0);
      for (const x of [-.88, .88]) for (const z of [-1.4, 1.4]) { const g = new k.THREE.Group(); g.rotation.order = 'YXZ'; g.position.set(x, .34, z); g.front = z < 0; if (W) { const m = W.wheel.clone(); if (x < 0) m.rotation.y = Math.PI; g.add(m); } else k.cyl(.34, .34, .26, '#191c1d', 0, 0, 0, { rot: [0, 0, Math.PI / 2], parent: g }); k.group.add(g); w.push(g); }
      return { w };
    },
    update({ w }, s) { for (const g of w) { if (g.front) g.rotation.y = s.steer ?? -Math.max(-1, Math.min(1, s.turn / grip)) * .6; g.rotation.x -= s.speed * s.dt / .34; } }
  });
  rival('juno', 'Juno', 'saloon', '#f4efe4', 0, 7.2, .72, 0, { width: 13, color: '#46424a', lines: true });
  rival('brick', 'Brick', 'muscle', '#3f5fa8', 19, 8.4, 1.05, 2.4, null);
  rival('kite', 'Kite', 'car', '#f7c948', 38, 7.8, .88, -1.2, null);
}
