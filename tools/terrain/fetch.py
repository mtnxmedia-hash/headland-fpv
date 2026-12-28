"""Download the public data for one stretch of real road: python3 fetch.py <work folder>
Then: python3 bake.py <work folder> ../../models/cedar-terrain.js     (needs numpy scipy pillow tifffile pyproj)
Height: USGS 3DEP. Photos: USGS / NAIP. All public domain. Road line: (c) OpenStreetMap contributors, ODbL.
To map another road, change the three settings below. SIZE is the detailed square in metres, FROM and TO are metres along the road."""
WAY, FROM, TO, SIZE, UTM = 1545298045, 1700, 4100, 1200., 32612
import io, json, math, os, sys, time, urllib.parse, urllib.request
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from pyproj import Transformer
from scipy import ndimage as nd
D = sys.argv[1]; os.makedirs(D, exist_ok=True); P = lambda f: os.path.join(D, f)
def get(url, ok, tries=12, wait=40):
    for i in range(tries): # these free services often answer 502 and work a moment later
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'map-builder'}), timeout=wait).read()
            if ok(r): return r
        except Exception as e: err = e
        time.sleep(2)
    raise SystemExit('gave up on ' + url)
if not os.path.exists(P('road.json')):
    q = f'[out:json];way({WAY});out geom;'; r = get('https://overpass-api.de/api/interpreter?data=' + urllib.parse.quote(q), lambda b: b'geometry' in b)
    json.dump([[p['lon'], p['lat']] for p in json.loads(r)['elements'][0]['geometry']], open(P('road.json'), 'w'))
W = np.array([Transformer.from_crs(4326, UTM, always_xy=True).transform(*p) for p in json.load(open(P('road.json')))]); S = np.r_[0, np.cumsum(np.hypot(*np.diff(W, axis=0).T))]
s = np.arange(FROM, TO, 5); R = np.c_[np.interp(s, S, W[:, 0]), np.interp(s, S, W[:, 1])]; cx, cy = (R.max(0) + R.min(0)) / 2; h = SIZE / 2; bb = [cx - h, cy - h, cx + h, cy + h]
json.dump(dict(bb=bb, A=FROM, B=TO, way=W.tolist()), open(P('meta.json'), 'w'))
tif = lambda b: b[:2] in (b'II', b'MM'); px = SIZE / 800 / 2; box = lambda a, m: ','.join('%.3f' % v for v in (a[0] - m, a[1] - m, a[2] + m, a[3] + m)); far = [cx - 1800, cy - 1800, cx + 1800, cy + 1800]
dem = 'https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage'; naip = 'https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPPlus/ImageServer/exportImage'
for f, u in (('dem.tif', f'{dem}?bbox={box(bb, px)}&size=801,801&pixelType=F32'), ('img.tif', f'{naip}?bbox={box(bb, px)}&size=2163,2163'), ('fdem.tif', f'{dem}?bbox={box(far, 0)}&size=720,720&pixelType=F32')):
    if not os.path.exists(P(f)): r = get(u + f'&bboxSR={UTM}&imageSR={UTM}&format=tiff&interpolation=RSP_BilinearInterpolation&f=image', tif); open(P(f), 'wb').write(r); print(f)
# the wide photo comes from ready-made map tiles
n = 1200; g = (np.arange(n) + .5) * 3 - 1800; mx, my = Transformer.from_crs(UTM, 3857, always_xy=True).transform(*np.meshgrid(cx + g, cy - g)); z = 15; E = 2 * math.pi * 6378137; t = E / 2 ** z; u = (mx + E / 2) / t; v = (E / 2 - my) / t
x0, x1, y0, y1 = int(u.min()), int(u.max()), int(v.min()), int(v.max()); M = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256, 3))
tile = lambda a: (*a, np.array(Image.open(io.BytesIO(get(f'https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer/tile/{z}/{a[1]}/{a[0]}', len, 5, 12))).convert('RGB')))
with ThreadPoolExecutor(6) as ex:
    for x, y, q in ex.map(tile, [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]): M[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = q
np.save(P('fimg.npy'), np.stack([nd.map_coordinates(M[..., k], [(v - y0) * 256 - .5, (u - x0) * 256 - .5], order=1) for k in range(3)], -1).astype('uint8')); print('done')
