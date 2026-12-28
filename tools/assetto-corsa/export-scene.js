// Paste into the browser console on the game page, with the map you want chosen in the menu.
// Returns everything build.mjs needs. Headland and Assetto Corsa both use metres with Y up, so positions carry over as they are.
function exportScene() {
  const s = window.sim, world = s.worlds[s.S.track], road = s.roadV(), T = THREE, meshes = [], solids = new Set();
  const skip = new Set(s.VEH.filter(v => v.m).map(v => v.m)), hex = c => '#' + c.clone().convertLinearToSRGB().getHexString();
  world.root.updateMatrixWorld(true);
  let terrain = null;
  const add = (geo, mat, color) => {
    const g = geo.index ? geo.toNonIndexed() : geo, p = g.attributes.position, v = new T.Vector3(), out = [];
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(mat); out.push(+v.x.toFixed(3), +v.y.toFixed(3), +v.z.toFixed(3)); }
    meshes.push({ color, p: out });
  };
  const walk = o => {
    if (skip.has(o)) return;
    if (o.isMesh) {
      if (o.material.vertexColors) terrain = Array.from(o.geometry.attributes.color.array, x => +x.toFixed(4));
      else if (o.material.polygonOffset) { /* the road ribbon: build.mjs makes a smoother one */ }
      else if (o.isInstancedMesh) {
        const m = new T.Matrix4(), c = new T.Color();
        for (let i = 0; i < o.count; i++) { o.getMatrixAt(i, m); m.premultiply(o.matrixWorld); if (o.instanceColor) o.getColorAt(i, c); else c.copy(o.material.color); add(o.geometry, m, hex(c)); }
      } else add(o.geometry, o.matrixWorld, hex(o.material.color));
    }
    o.children.forEach(walk);
  };
  walk(world.root);
  for (const list of world.cells.values()) for (const c of list) solids.add(c);
  return {
    n: Math.sqrt(world.hg.length) - 1, size: 900, heights: Array.from(world.hg, x => +x.toFixed(4)), terrain, meshes,
    road: { width: road.road.width, p: road.P.map(p => [p.x, p.y, p.z]), yaw: road.Y.slice(), len: road.len },
    solids: [...solids].map(c => ({ t: c.t, p: c.p.toArray(), q: c.q?.toArray(), h: c.h?.toArray(), r: c.r, y0: c.y0, y1: c.y1 }))
  };
}
