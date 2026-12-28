# Headland FPV

**[Play it in your browser](https://mtnxmedia-hash.github.io/headland-fpv/)**

A drone simulator that runs in a browser. To run your own copy, open `index.html` in Chrome, Edge or Firefox. There is no build step.
It needs an internet connection the first time, to load three.js and the fonts.

## Use a drone controller

Plug the radio in with USB (a phone may need a USB-C or OTG adapter), then choose "Set up my controller" in the menu
and follow the prompts. It learns which stick is which, so any radio that acts as a USB joystick should work.
On EdgeTX and OpenTX radios, choose USB Joystick when it asks. If the radio doesn't show up on a computer, Chrome and
Edge also offer "Pick it from a list".

## Play live with friends

In the menu, under "Race a friend live", one player makes a room and shares the code or link. Up to 8 can join.
It works on the hosted game and in a downloaded copy.

Players connect directly to each other, so people in a room could see each other's IP address. The free public
[PeerJS](https://peerjs.com) server introduces them, and may relay the connection if a direct one isn't possible.

## What's in it

- Two gate-racing tracks with lap times and a ghost of your best lap
- Chase mode: a sprint boat, drift car, dirt bike and helicopter
- A moon base with low gravity
- A canyon touge where you can drive a drift car or film one with the drone
- Cedar Mountain touge: 2.4 km of a real mountain road above Cedar City, Utah, at true scale, with spectators and three rivals to chase
- A drift park, a tandem drift coach and replays
- Easy, Angle and Acro flight modes
- Keyboard, touch, gamepad, RC radio and steering wheel

## Drive with Assetto Corsa

Someone with the original Assetto Corsa on Windows can drive the canyon touge there while friends in the same room
chase and film the car by drone. [Download the track and link](https://mtnxmedia-hash.github.io/headland-fpv/assetto-corsa/headland-assetto-corsa.zip)
and follow the README inside. This part is new and still needs testing on real Windows PCs, so please report how it goes.

### Tandem coach inside Assetto Corsa

The same coach as the drift park, running in the real game on any track: a panel on the lead car, who drifts like you, a run
review and a drone camera. It needs Windows and Custom Shaders Patch.
[Download the coach](https://mtnxmedia-hash.github.io/headland-fpv/assetto-corsa/headland-tandem-coach.zip) and follow the README inside.
It passes its tests outside the game (`tools/assetto-corsa/coach/test.py`) but has not been run in the real game yet.

To rebuild the track after changing `addons/touge.js`, turn on "Lower graphics", reload, run `tools/assetto-corsa/export-scene.js` in the browser console,
save the result as `scene.json`, then run `node tools/assetto-corsa/build.mjs scene.json assetto-corsa` and zip it.

## Tandem drifting

Pick **Quarry drift park** and chase Juno, Brick or Kite, or make a room and tandem with a friend.

- A panel on the lead car shows your gap, angle and speed against theirs, when to brake, and how well you timed each switch.
- The menu shows your drift style, how closely every driver matches it, and each corner side by side.
- After a run, press **G** or tap the score to watch it back in 3D with notes on what to fix. **C** changes the camera, and one
  of the views is a drone that films both cars by itself.
- In a room, open the menu and tap **Drop in behind** to start a tandem with a friend.

The scoring is plain maths on recorded car positions. It lives in `tandem.js`.

## Detailed models

The cars, drift park, quad and trees are built in Blender by the scripts in `tools/blender`, then saved to `models/` as small script
files. To change one, edit its script and run, for example:

    blender -b --factory-startup -P tools/blender/car.py -- models/car.js preview-folder

In an add-on, `k.model('car', { paint: '#ff3d6e' })` returns the parts, or nothing if the
models did not load, so keep a simple version to fall back to. `k.plant('pine', [[x, y, z, size], ...], colours)` plants trees, and returns false when
"Lower graphics" is on.

## Make an add-on

See [CONTRIBUTING.md](CONTRIBUTING.md) for how to send it in.

Every vehicle and map outside the main island is a small file in `addons/`. To add one:

1. Copy the closest file in `addons/` and rename it.
2. Change the `id` (it must be unique), the `name` and whatever else you like.
3. Add `<script src="addons/your-file.js"></script>` next to the others near the top of the script section in `index.html`.
4. Reload. If your vehicle fails to load, the game shows its name and the error and keeps running.

Distances are metres, speeds are metres per second. `x` is east, `z` is south, `y` is up. The launch pad is at `x 0, z 28`.

### Track

```js
HEADLAND.push({
  type: 'track', id: 'sprint', name: 'Short sprint', desc: 'Four quick gates.',
  // [x, z, height above ground, kind]. The first must be 'start'. '' is a point to fly past, with no gate.
  points: [[0, 10, 2.3, 'start'], [-30, -30, 2.3, 'gate'], [-70, 0, 6, 'ring'], [-40, 50, 2.3, 'gate'], [-8, 55, 3, '']]
});
```

Kinds: `start`, `gate`, `ring`, `tunnel`. Trees move out of the way by themselves.

### Vehicle

| Field | What it does |
| --- | --- |
| `map` | Where it lives: `headland` (default), `moon`, or the id of your map |
| `surface` | Leave out for ground, or `'water'` or `'air'` |
| `path` | Closed loop of `[x, z]` points, or `[x, z, height]` in the air |
| `speed`, `grip` | Top speed, and how hard it corners. Low grip slows it more in bends |
| `lean`, `slip`, `nose` | Leaning into turns, sliding, and nose-down pitch at speed |
| `open` | `true` makes the path a one-way run with a start and an end, instead of a loop |
| `jumps` | Ramps, as fractions of the lap from 0 to 1 |
| `offset` | Seconds behind the clock, so two cars can share one path in tandem |
| `road` | `{ width, color }` paints a road under it |
| `hit` | Solid spheres, `[x, y, z, radius]` |
| `trail` | Spray, smoke or dust. Add `slip: true` to show it only when sliding |
| `build(k)` | Draw it with `k.box`, `k.cyl`, `k.ball` or `k.add`. The front faces `-z` and the ground is `y 0` |
| `update(parts, s)` | Every frame. `parts` is what `build` returned. `s` has `t`, `dt`, `speed`, `turn`, `air` |

Vehicles run off the clock, so everyone in a session sees them in the same place.

### Map

See `addons/moon.js`, or `addons/touge.js` for terrain shaped around a road. A map sets `gravity`, `air` (0 or 1), `sky` (`'day'` or `'space'`), `fog`, `sun`, `ambient`,
a `height(x, z)` function, a `color(...)` function, and a `build(k)` function for buildings.
Add `drive: { car: 'lead' }` to let people drive that vehicle on the map. It needs one vehicle there with a `road`.
Its `build` gets `k.tint`, the player's colour, and its `update` gets `s.steer`, the front wheel angle.
For a big map, set `size` (metres across, 900 if left out) and `cells` (220 if left out), `pad: [x, z]` for the drone's start, and `far` for the land
around it. `sky: 'clear'` is a blue daytime sky. `k.forest({ pine: { list, cols } })` draws thousands of trees and `k.meadow(pick)` grows grass around the camera.
`addons/cedar-mountain.js` uses all of these.

### Your own local road

`tools/terrain` turns public survey data into a map. Set the road's OpenStreetMap number in `fetch.py`, run `fetch.py`, then `bake.py`.
The data it uses covers the United States.

`k.solidBox`, `k.solidCylinder` and `k.solidBall` make things you can hit.

## License

MIT. See `LICENSE`.

The Cedar Mountain terrain in `models/cedar-terrain.js` comes from the U.S. Geological Survey's 3DEP height data and USGS/NAIP aerial photos, which are
public domain. Its road line is © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), under the Open Database License.
