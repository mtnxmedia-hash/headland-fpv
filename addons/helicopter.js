// Helicopter: a scenic loop around the headland.
HEADLAND.push({
  type: 'vehicle', id: 'heli', name: 'Helicopter',
  surface: 'air', speed: 19, grip: 6, lean: .8, nose: .14,
  // [x, z, height above ground]
  path: [[160, 30, 26], [150, -110, 30], [30, -175, 32], [-110, -150, 34], [-185, -20, 30], [-130, 120, 28], [20, 165, 22], [125, 120, 20]],
  hit: [[0, 1.5, -.4, 1.5], [0, 1.9, 2.8, .6], [0, 3.1, 0, .9], [2.4, 3.1, 0, .5], [-2.4, 3.1, 0, .5], [0, 3.1, 2.4, .5], [0, 3.1, -2.4, .5]],
  build(k) {
    k.ball(1.35, '#e8375f', 0, 1.5, -.3, { scale: [.85, .85, 1.35], detail: 2 });
    k.ball(1.2, '#1b3b40', 0, 1.62, -.72, { scale: [.84, .78, 1.2], detail: 2, rough: .15 });
    k.cyl(.14, .38, 4, '#e8375f', 0, 1.8, 3, { rot: [Math.PI / 2, 0, 0] });
    k.box(.1, 1.3, .7, '#f7f1e6', 0, 2.3, 4.8, { rot: [.35, 0, 0] }); k.box(1.5, .07, .4, '#f7f1e6', 0, 1.8, 4.2);
    k.cyl(.1, .14, .7, '#555', 0, 2.9, 0);
    for (const x of [-.95, .95]) { k.cyl(.06, .06, 3, '#333b3d', x, .06, -.2, { rot: [Math.PI / 2, 0, 0] }); for (const z of [-.9, .5]) k.cyl(.045, .045, .8, '#333b3d', x * .8, .42, z, { rot: [0, 0, x < 0 ? -.35 : .35] }); }
    const r = new k.THREE.Group(); r.position.y = 3.2; k.group.add(r);
    for (const a of [0, Math.PI / 2]) k.box(6.6, .05, .24, '#22292b', 0, 0, 0, { rot: [0, a, 0], parent: r });
    k.cyl(3.3, 3.3, .01, '#cfd8d8', 0, 3.2, 0, { alpha: .14, sides: 30 });
    const tail = new k.THREE.Group(); tail.position.set(.16, 2.2, 4.85); k.group.add(tail);
    k.box(.04, 1.2, .12, '#22292b', 0, 0, 0, { parent: tail }); k.box(.04, .12, 1.2, '#22292b', 0, 0, 0, { parent: tail });
    const l = k.ball(.1, '#ffffff', 0, .5, -.6, { glow: 2 });
    return { r, tail, l };
  },
  update(p, s) { p.r.rotation.y = s.t * 31 % 6.283; p.tail.rotation.x = s.t * 47 % 6.283; p.l.visible = s.t % 1 < .15; }
});
