// Drift car: slides around a tarmac loop beside the meadow.
HEADLAND.push({
  type: 'vehicle', id: 'car', name: 'Drift car',
  speed: 21, grip: 10, slip: .85, lean: -.08,
  road: { width: 9, color: '#57504f' },
  path: [[40, 72], [70, 50], [115, 47], [142, 72], [126, 97], [97, 88], [80, 106], [106, 130], [80, 146], [45, 122], [28, 97]],
  hit: [[0, .7, 1.1, 1], [0, .7, -1.1, 1]],
  trail: { color: '#f2ebe4', size: 1, life: 1.3, rate: 24, up: 1, slip: true, at: [[.8, .25, 1.4], [-.8, .25, 1.4]] },
  build(k) {
    const w = [];
    const H = k.model && k.model('car', { paint: '#1f8a8c' }); // the detailed Blender car, if the models loaded
    if (H) {
      k.group.add(H.body);
      for (const x of [-.88, .88]) for (const z of [-1.4, 1.4]) { const g = new k.THREE.Group(), m = H.wheel.clone(); g.position.set(x, .34, z); g.front = z < 0; if (x < 0) m.rotation.y = Math.PI; g.add(m); k.group.add(g); w.push(g); }
      return { w };
    }
    k.box(1.86, .5, 4.3, '#1f8a8c', 0, .56, 0);
    k.box(1.7, .16, 1.3, '#17696b', 0, .88, -1.35);
    k.box(1.5, .5, 1.9, '#1a2326', 0, 1.06, .25);
    k.box(1.4, .08, 1.5, '#1f8a8c', 0, 1.34, .3);
    k.box(1.9, .14, .3, '#f7c948', 0, .36, -2.15);
    k.box(1.8, .06, .4, '#1a2326', 0, 1.35, 2); for (const x of [-.6, .6]) k.box(.06, .5, .1, '#1a2326', x, 1.1, 2);
    for (const x of [-.65, .65]) { k.box(.36, .14, .06, '#fff3c9', x, .66, -2.16, { glow: 1 }); k.box(.42, .12, .06, '#ff2b2b', x, .7, 2.16, { glow: 1 }); }
    k.box(.3, .02, 4.32, '#f7f1e6', 0, .97, -.02, { scale: [1, 1, .3] });
    for (const x of [-.86, .86]) for (const z of [-1.35, 1.35]) {
      const g = new k.THREE.Group(); g.position.set(x, .34, z); k.group.add(g);
      k.cyl(.34, .34, .26, '#191c1d', 0, 0, 0, { rot: [0, 0, Math.PI / 2], parent: g });
      k.cyl(.2, .2, .28, '#f7c948', 0, 0, 0, { rot: [0, 0, Math.PI / 2], sides: 6, parent: g });
      w.push(g); g.front = z < 0;
    }
    return { w };
  },
  // front wheels steer against the slide
  update({ w }, s) { for (const g of w) { if (g.front) { g.rotation.order = 'YXZ'; g.rotation.y = -Math.max(-1, Math.min(1, s.turn / 10)) * .6; } g.rotation.x -= s.speed * s.dt / .34; } }
});
