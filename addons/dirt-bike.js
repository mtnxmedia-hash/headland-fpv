// Dirt bike: a trail through the western hills with kicker ramps.
HEADLAND.push({
  type: 'vehicle', id: 'bike', name: 'Dirt bike',
  speed: 17, grip: 9, lean: .9,
  road: { width: 3.4, color: '#a3734b' },
  jumps: [.09, .3, .55, .8],
  path: [[-120, 100], [-163, 92], [-196, 50], [-204, -8], [-192, -66], [-162, -116], [-112, -148], [-70, -134], [-92, -112], [-140, -96], [-164, -48], [-158, 8], [-150, 58]],
  hit: [[0, .7, 0, .7], [0, 1.4, 0, .45]],
  trail: { color: '#c79a6c', size: .7, life: 1, rate: 20, up: 1.6, at: [[0, .1, .9]] },
  build(k) {
    const T = k.THREE, w = [];
    for (const z of [-.72, .72]) { const g = new T.Group(); g.position.set(0, .36, z); k.group.add(g); k.add(new T.TorusGeometry(.3, .07, 7, 16), '#1c1f20', 0, 0, 0, { rot: [0, Math.PI / 2, 0], parent: g }); k.box(.03, .56, .05, '#c9ced0', 0, 0, 0, { parent: g }); k.box(.03, .05, .56, '#c9ced0', 0, 0, 0, { parent: g }); w.push(g); }
    k.box(.24, .34, .5, '#33393b', 0, .55, 0); k.box(.26, .22, .55, '#ff8a3d', 0, .86, -.15); k.box(.22, .09, .8, '#1c1f20', 0, .93, .42);
    k.box(.2, .05, .5, '#ff8a3d', 0, .98, .85, { rot: [.25, 0, 0] }); k.box(.2, .04, .5, '#ff8a3d', 0, .8, -.85, { rot: [-.1, 0, 0] });
    for (const x of [-.1, .1]) k.box(.05, .8, .05, '#c9ced0', x, .72, -.62, { rot: [.3, 0, 0] });
    k.box(.75, .05, .05, '#1c1f20', 0, 1.12, -.48);
    // rider
    k.box(.38, .62, .28, '#4a6fb5', 0, 1.42, .1, { rot: [-.45, 0, 0] }); k.ball(.18, '#f7f1e6', 0, 1.84, -.14); k.box(.22, .08, .12, '#222', 0, 1.84, -.28);
    for (const x of [-.24, .24]) { k.box(.1, .1, .62, '#4a6fb5', x, 1.35, -.24, { rot: [-.45, 0, 0] }); k.box(.14, .14, .5, '#e9e2d3', x * .8, 1.05, .1); k.box(.13, .55, .14, '#222b2e', x * .9, .72, -.08); }
    return { w };
  },
  update({ w }, s) { for (const g of w) g.rotation.x -= s.speed * s.dt / .36; }
});
