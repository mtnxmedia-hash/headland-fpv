// Moon base: low gravity, no air, a standing rocket and a wreck you can fly through.
{
  const craters = [[-120, -40, 46, 11], [90, 110, 38, 9], [-60, 130, 30, 7], [170, -60, 52, 13], [30, -190, 44, 10], [-210, 90, 60, 14], [-170, -190, 55, 12], [220, 190, 60, 13], [-20, 240, 40, 9], [60, 20, 9, 2], [-34, 34, 7, 1.6], [-70, -120, 14, 3.4], [110, -150, 20, 5], [20, 75, 11, 2.4]];
  const flat = (x, z, cx, cz, r) => { const d = Math.hypot(x - cx, z - cz); return Math.min(1, Math.max(0, (d - r) / 14)); };
  HEADLAND.push({
    type: 'map', id: 'moon', name: 'Moon base', desc: 'One-sixth gravity, a rocket and a wreck to fly through.',
    gravity: 1.62, air: 0, sky: 'space', fog: ['#000000', 170, 440], sun: ['#fff6ea', 3.6], ambient: .22,
    height(x, z, { fbm, smooth }) {
      let y = 6 + (fbm(x * .02 + 3, z * .02) - .5) * 5 + smooth(180, 380, Math.hypot(x, z)) * fbm(x * .012, z * .012 + 8) * 60;
      for (const [cx, cz, r, d] of craters) { const q = Math.hypot(x - cx, z - cz) / r; if (q < 1.6) y += q < 1 ? d * (q * q * 1.25 - 1) : d * .25 * Math.max(0, 1 - (q - 1) / .6); }
      const k = Math.min(flat(x, z, 0, 0, 30), flat(x, z, 34, -52, 24), flat(x, z, -48, -34, 14));
      return 6 + (y - 6) * k;
    },
    color(x, z, y, slope, { noise }) { const v = Math.round(142 + noise(x * .05, z * .05) * 44 - slope * 90); return `rgb(${v},${v - 3},${v - 9})`; },
    build(k) {
      const g = k.ground, T = k.THREE;
      { // rocket, 46 m tall, on four legs
        const x = 34, z = -52, y = g(x, z);
        k.cyl(13, 14, .8, '#77777a', x, y + .2, z, { sides: 32 }); k.solidCylinder(x, y - 1, z, 13.4, 1.6);
        k.cyl(4, 4, 27, '#dfe3e6', x, y + 19, z, { sides: 28, metal: .55, rough: .32 }); k.cyl(4.03, 4.03, 1.4, '#ff3d6e', x, y + 26, z, { sides: 28 }); k.cyl(4.03, 4.03, .5, '#24282b', x, y + 12, z, { sides: 28 });
        for (const [a, b, h, yy] of [[3.4, 4, 4, 34.5], [2.1, 3.4, 4.5, 38.7], [.3, 2.1, 4.6, 43.2]]) k.cyl(a, b, h, '#dfe3e6', x, y + yy, z, { sides: 28, metal: .55, rough: .32 });
        for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + .6, c = Math.cos(a), s = Math.sin(a); k.box(4.2, 7, .35, '#24282b', x + c * 5.2, y + 9, z + s * 5.2, { rot: [0, -a, 0] }); k.box(.5, 7.6, .5, '#8d979a', x + c * 6, y + 3.6, z + s * 6, { rot: [0, -a, .38] }); k.cyl(1, 1.1, .3, '#8d979a', x + c * 7.4, y + .8, z + s * 7.4); k.solidCylinder(x + c * 5.6, y, z + s * 5.6, .8, 12); }
        for (let i = 0; i < 3; i++) { const a = i * 2.094; k.cyl(.6, 1.2, 2, '#3a3f42', x + Math.cos(a) * 1.8, y + 4.8, z + Math.sin(a) * 1.8); }
        for (let i = 0; i < 5; i++) k.box(.9, .9, .1, '#ffe2a0', x - 2 + i, y + 31, z + 3.95 - Math.abs(i - 2) * .3, { glow: 1.6 });
        k.solidCylinder(x, y + 4, z, 4, 33); k.solidCylinder(x, y + 37, z, 2.6, 8);
      }
      { // wreck: a hull 56 m long, open at both ends, with holes torn in it
        const cx = -48, cz = -34, y = g(cx, cz) + 5.6, w = .5, n = 12, R = 6.4, col = ['#b7bec2', '#a7afb4', '#c5cbce'], q = new T.Quaternion(), e = new T.Euler();
        for (let i = 0; i < 14; i++) for (let j = 0; j < n; j++) {
          if ((i * 7 + j * 5) % 11 < 2 && j > 2) continue; const a = j / n * 6.2832, along = (i - 6.5) * 4;
          const lx = Math.sin(a) * R, ly = -Math.cos(a) * R; e.set(0, w, a, 'YXZ'); q.setFromEuler(e);
          k.solidBox(3.5, .22, 3.96, cx + Math.cos(w) * lx + Math.sin(w) * along, y + ly, cz - Math.sin(w) * lx + Math.cos(w) * along, (j == 6 || j == 3) ? '#ff3d6e' : col[(i + j) % 3], 0, true, q.clone());
        }
        for (const i of [-7, -3, 1, 5]) { const m = k.add(new T.TorusGeometry(6, .16, 6, 24), '#ffb84d', cx + Math.sin(w) * i * 4, y, cz + Math.cos(w) * i * 4, { rot: [0, w, 0], glow: 1.3 }); m.castShadow = false; }
      }
      // domes joined by tubes, solar panels, a flag and boulders
      for (const [x, z, r] of [[-14, -62, 7], [2, -74, 5], [-28, -76, 5]]) { const y = g(x, z); k.ball(r, '#e6e9ea', x, y, z, { detail: 2 }); k.cyl(r * 1.03, r * 1.03, .7, '#ff3d6e', x, y + .5, z, { sides: 24 }); k.box(1.6, 1.4, .3, '#ffe2a0', x, y + 1.6, z + r * .93, { glow: 1.4 }); k.solidBall(x, y, z, r); }
      for (const [x, z, w, l] of [[-6, -68, .93, 9], [-21, -69, -.8, 9]]) k.solidBox(l, 2, 2, x, g(x, z) + 1, z, '#c9cfd1', -w + Math.PI * .5 - .3);
      for (let i = 0; i < 5; i++) { const x = 14 + i * 5, z = -88, y = g(x, z); k.solidBox(.16, 2, .16, x, y + 1, z, '#8d979a'); k.box(4.2, .1, 2.6, '#26478d', x, y + 2.2, z, { rot: [.6, 0, 0], metal: .4, rough: .25 }); }
      k.solidBox(.1, 5, .1, 6, g(6, 14) + 2.5, 14, '#eeeeee'); k.box(2, 1.1, .05, '#ff3d6e', 7.05, g(6, 14) + 4.4, 14);
      for (let i = 0; i < 130; i++) { const a = k.rnd() * 6.283, d = 40 + k.rnd() * 260, x = Math.cos(a) * d, z = Math.sin(a) * d, r = .5 + k.rnd() ** 3 * 4; if (Math.hypot(x - 34, z + 52) < 22 || Math.hypot(x + 48, z + 34) < 36 || Math.hypot(x + 12, z + 70) < 24 || Math.abs(Math.hypot(x, z) - 95) < 24) continue; k.ball(r, '#8f8d88', x, g(x, z) + r * .2, z, { detail: 0, rough: 1, rot: [a, d, 0] }); k.solidBall(x, g(x, z) + r * .2, z, r * .9); }
    }
  });
}
HEADLAND.push({
  type: 'vehicle', id: 'rover', name: 'Moon buggy', map: 'moon', speed: 10, grip: 3.4, lean: -.05, slip: .3,
  road: { width: 3, color: '#77746f' },
  path: [[88, 0], [80, 52], [36, 88], [-14, 96], [-66, 74], [-98, 30], [-100, -8], [-88, -78], [-44, -100], [8, -104], [62, -92], [92, -46]],
  hit: [[0, .8, 0, 1.3]],
  trail: { color: '#aaa7a0', size: .5, life: 1.8, rate: 14, up: 1.6, at: [[.9, .1, 1.3], [-.9, .1, 1.3]] },
  build(k) {
    const w = [];
    k.box(1.5, .2, 3, '#c9cfd1', 0, .75, 0); k.box(1.3, .12, .9, '#ffb84d', 0, .95, 1); for (const x of [-.35, .35]) { k.box(.5, .1, .5, '#26478d', x, 1, .1); k.box(.5, .6, .1, '#26478d', x, 1.3, .38); k.box(.44, .6, .36, '#f7f7f4', x, 1.35, .1); k.ball(.25, '#f7f7f4', x, 1.86, .08); k.box(.3, .18, .1, '#e0a13a', x, 1.88, -.16, { metal: .7, rough: .2 }); }
    k.cyl(.03, .03, 1.5, '#ddd', .6, 1.6, -1.2); k.cyl(.6, .1, .22, '#f7f7f4', .6, 2.4, -1.2, { rot: [-.6, 0, 0] }); k.box(.3, .12, .05, '#fff3c9', -.4, .8, -1.52, { glow: 2 });
    for (const x of [-1, 1]) for (const z of [-1.1, 1.1]) { const g = new k.THREE.Group(); g.position.set(x, .45, z); k.group.add(g); k.cyl(.45, .45, .3, '#5a5d60', 0, 0, 0, { rot: [0, 0, Math.PI / 2], sides: 10, parent: g }); w.push(g); }
    return { w };
  },
  update({ w }, s) { for (const g of w) g.rotation.x -= s.speed * s.dt / .45; }
});
HEADLAND.push({
  type: 'vehicle', id: 'ship', name: 'Spaceship', map: 'moon', surface: 'air', speed: 14, grip: 4, lean: 1.1, nose: .05,
  path: [[70, 30, 14], [20, 70, 9], [-60, 60, 16], [-105, 0, 12], [-90, -90, 18], [-20, -120, 26], [60, -100, 22], [90, -40, 12]],
  hit: [[0, 1, 0, 1.6], [0, 1, 2.6, 1.4], [0, 1, -3, 1], [3, .8, 2.2, .7], [-3, .8, 2.2, .7]],
  trail: { color: '#8fd8ff', size: .5, life: .35, rate: 30, up: 0, at: [[1.1, 1, 4.6], [-1.1, 1, 4.6]] },
  build(k) {
    const T = k.THREE, s = new T.Shape(); s.moveTo(0, -1.5); s.lineTo(4.4, 3); s.lineTo(4.4, 3.9); s.lineTo(-4.4, 3.9); s.lineTo(-4.4, 3);
    const g = new T.ExtrudeGeometry(s, { depth: .22, bevelEnabled: false }); g.rotateX(Math.PI / 2); k.add(g, '#c3cace', 0, 1, 0);
    k.cyl(.35, 1.15, 5, '#e6e9ea', 0, 1.1, -2.2, { rot: [-Math.PI / 2, 0, 0], sides: 8 }); k.cyl(1.15, 1.3, 4.2, '#d3d9dc', 0, 1.1, 2.2, { rot: [-Math.PI / 2, 0, 0], sides: 8 });
    k.ball(.75, '#173b52', 0, 1.8, -.9, { scale: [.8, .7, 1.7], rough: .1, detail: 2 });
    for (const x of [-1.1, 1.1]) { k.cyl(.55, .7, 3, '#7b858a', x, 1.1, 3, { rot: [Math.PI / 2, 0, 0] }); k.cyl(.45, .45, .1, '#8fd8ff', x, 1.1, 4.52, { rot: [Math.PI / 2, 0, 0], glow: 3 }); k.box(.14, 1.8, 1.4, '#ff3d6e', x * 3.9, 1.5, 3.2, { rot: [.25, 0, 0] }); }
    const l = k.ball(.14, '#ff5050', 0, 2.4, 2.4, { glow: 3 }); return { l };
  },
  update(p, s) { p.l.visible = s.t % 1.2 < .2; }
});
