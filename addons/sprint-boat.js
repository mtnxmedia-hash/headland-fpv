// Sprint boat: laps the island just offshore.
HEADLAND.push({
  type: 'vehicle', id: 'boat', name: 'Sprint boat',
  surface: 'water', speed: 20, grip: 14, slip: .45, lean: .35, nose: -.06,
  // walk outward from the island until the water is deep, then weave a little
  path({ ground, noise }) {
    const n = 44, r = [];
    for (let i = 0; i < n; i++) {
      const a = i / n * Math.PI * 2; let d = 200;
      for (let q = 200; q < 445; q += 3) if (ground(Math.cos(a) * q, Math.sin(a) * q) > -2.5) d = q;
      r.push(Math.min(d + 20, 440));
    }
    return r.map((_, i) => {
      const a = i / n * Math.PI * 2, d = Math.max(r[(i + n - 1) % n], r[i], r[(i + 1) % n]) + (i % 2 ? 9 : 0);
      return [Math.cos(a) * d, Math.sin(a) * d];
    });
  },
  hit: [[0, .5, 1, 1.1], [0, .5, -1, .9]],
  trail: { color: '#ffffff', size: .8, life: 1, rate: 26, up: 3.2, at: [[.5, .2, 2.4], [-.5, .2, 2.4]] },
  build(k) {
    const T = k.THREE, s = new T.Shape();
    s.moveTo(-.95, 2.1); s.lineTo(.95, 2.1); s.lineTo(1, -.4); s.quadraticCurveTo(.7, -1.9, 0, -2.6); s.quadraticCurveTo(-.7, -1.9, -1, -.4);
    const g = new T.ExtrudeGeometry(s, { depth: .5, bevelEnabled: true, bevelSize: .1, bevelThickness: .12, bevelSegments: 1 });
    g.rotateX(Math.PI / 2);
    k.add(g, '#ff3d6e', 0, .68, 0);
    k.box(1.3, .1, 1.7, '#1b2224', 0, .76, .1);
    k.box(.16, .03, 2.2, '#f7f1e6', 0, .82, -1.4);
    for (const x of [-.32, .32]) { k.box(.44, .6, .4, '#222b2e', x, 1, .35); k.ball(.2, x < 0 ? '#f7c948' : '#f7f1e6', x, 1.5, .15); k.box(.4, .45, .3, '#1f8a8c', x, 1.15, .2); }
    for (const x of [-.7, .7]) for (const z of [-.45, .75]) k.cyl(.04, .04, 1.2, '#e9e2d3', x, 1.4, z);
    for (const z of [-.45, .75]) k.box(1.44, .08, .08, '#e9e2d3', 0, 2, z);
    for (const x of [-.7, .7]) k.box(.08, .08, 1.24, '#e9e2d3', x, 2, .15);
    k.box(.7, .55, .9, '#8d979a', 0, 1.05, 1.4, { metal: .5 });
    k.box(.35, .3, .4, '#d8dcdc', 0, 1.48, 1.35, { metal: .6 });
    for (const x of [-.5, .5]) for (const z of [1.1, 1.4, 1.7]) k.cyl(.05, .05, .5, '#d8dcdc', x, 1.3, z, { rot: [0, 0, x < 0 ? .5 : -.5], metal: .6 });
  }
});
