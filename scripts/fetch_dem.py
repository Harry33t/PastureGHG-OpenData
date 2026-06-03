"""Fetch a real DEM for a lon/lat bbox from AWS terrain tiles (terrarium, no key),
mosaic, and return (lon_grid, lat_grid, elev). Cached to data_raw/dem/."""
import os, math, io, time, urllib.request, numpy as np
from PIL import Image

def _get(url, tries=5):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            return urllib.request.urlopen(req, timeout=45).read()
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(0.6 * (k + 1))

def _deg2tile(lon, lat, z):
    n = 2**z
    return (lon+180)/360*n, (1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n

def _tile2deg(x, y, z):
    n = 2**z
    lon = x/n*360-180
    lat = math.degrees(math.atan(math.sinh(math.pi*(1-2*y/n))))
    return lon, lat

def fetch_dem(W, S, E, N, z=12, cache="data_raw/dem"):
    os.makedirs(cache, exist_ok=True)
    key = f"{cache}/dem_{W:.3f}_{S:.3f}_{E:.3f}_{N:.3f}_z{z}.npz"
    if os.path.exists(key):
        d = np.load(key); return d["lon"], d["lat"], d["elev"]
    x0, y1 = _deg2tile(W, S, z); x1, y0 = _deg2tile(E, N, z)
    xs = range(int(math.floor(x0)), int(math.floor(x1))+1)
    ys = range(int(math.floor(y0)), int(math.floor(y1))+1)
    rows = []
    for ty in ys:
        cols = []
        for tx in xs:
            tp = f"{cache}/t_{z}_{tx}_{ty}.png"
            if not os.path.exists(tp):
                url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{tx}/{ty}.png"
                req = urllib.request.Request(url, headers={"User-Agent": "demo/1.0"})
                open(tp, "wb").write(_get(url))
            im = np.asarray(Image.open(tp).convert("RGB")).astype(float)
            cols.append((im[:, :, 0]*256 + im[:, :, 1] + im[:, :, 2]/256) - 32768)
        rows.append(np.hstack(cols))
    elev = np.vstack(rows)                       # full mosaic
    # geo extent of the mosaic
    lon_w, lat_n = _tile2deg(xs[0], ys[0], z)
    lon_e, lat_s = _tile2deg(xs[-1]+1, ys[-1]+1, z)
    H, Wd = elev.shape
    lon = np.linspace(lon_w, lon_e, Wd); lat = np.linspace(lat_n, lat_s, H)
    # crop to bbox
    ix = (lon >= W) & (lon <= E); iy = (lat >= S) & (lat <= N)
    lon, lat, elev = lon[ix], lat[iy], elev[np.ix_(iy, ix)]
    np.savez_compressed(key, lon=lon, lat=lat, elev=elev)
    return lon, lat, elev

def fetch_imagery(W, S, E, N, z=14, cache="data_raw/imagery"):
    """ESRI World Imagery (satellite) mosaic for a bbox -> (lon, lat, rgb HxWx3). Cached."""
    os.makedirs(cache, exist_ok=True)
    key = f"{cache}/img_{W:.3f}_{S:.3f}_{E:.3f}_{N:.3f}_z{z}.npz"
    if os.path.exists(key):
        d = np.load(key); return d["lon"], d["lat"], d["rgb"]
    x0, y1 = _deg2tile(W, S, z); x1, y0 = _deg2tile(E, N, z)
    xs = range(int(math.floor(x0)), int(math.floor(x1))+1)
    ys = range(int(math.floor(y0)), int(math.floor(y1))+1)
    rows = []
    for ty in ys:
        cols = []
        for tx in xs:
            tp = f"{cache}/t_{z}_{tx}_{ty}.jpg"
            if not os.path.exists(tp):
                url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{ty}/{tx}"
                open(tp, "wb").write(_get(url))
            cols.append(np.asarray(Image.open(tp).convert("RGB")))
        rows.append(np.hstack(cols))
    rgb = np.vstack(rows)
    lon_w, lat_n = _tile2deg(xs[0], ys[0], z); lon_e, lat_s = _tile2deg(xs[-1]+1, ys[-1]+1, z)
    H, Wd = rgb.shape[:2]
    lon = np.linspace(lon_w, lon_e, Wd); lat = np.linspace(lat_n, lat_s, H)
    ix = (lon >= W) & (lon <= E); iy = (lat >= S) & (lat <= N)
    lon, lat, rgb = lon[ix], lat[iy], rgb[np.ix_(iy, ix)]
    np.savez_compressed(key, lon=lon, lat=lat, rgb=rgb)
    return lon, lat, rgb

if __name__ == "__main__":
    lo, la, e = fetch_dem(6.297, 50.449, 6.553, 50.651)
    print("DEM grid:", e.shape, "elev %.0f..%.0f m" % (e.min(), e.max()))
    ilo, ila, rgb = fetch_imagery(6.297, 50.449, 6.553, 50.651)
    print("imagery:", rgb.shape, "mean RGB", rgb.reshape(-1, 3).mean(0).round(0))
