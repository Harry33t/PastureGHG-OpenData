"""
High-end interactive 3D demo (plotly) from the project's real experiment data.
Outputs a single self-contained HTML page:  outputs/demo/index.html
  - 3D N2O risk terrain over 5,432 real grassland paddocks + LI-COR sites floating above
  - 3D flux-ridge surface of the real sheep-urine chamber experiment (the hot moment as a ridge)
  - interactive sampling-strategy explorer (toggle random / chase-hotspots / stratified)
Open the HTML in any browser and rotate/zoom — no server needed.
Reproduce: python3 scripts/build_3d_demo.py
"""
import os, sys, math, numpy as np, pandas as pd, geopandas as gpd, warnings
from scipy.interpolate import griddata
import plotly.graph_objects as go
warnings.filterwarnings("ignore")

OUT = "outputs/demo"; import os; os.makedirs(OUT, exist_ok=True)
ACCENT = "#1b7f5c"

# ======================================================= 1) 3D RISK ON REAL TERRAIN
from scipy.spatial import cKDTree
from scipy.interpolate import interpn
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_dem import fetch_dem

g = gpd.read_parquet("outputs/parcel_risk_scores.parquet").to_crs(4326)
cent = g.geometry.centroid
clon, clat = cent.x.to_numpy(), cent.y.to_numpy()
risk = g["n2o_risk"].to_numpy()
W, S, E, N = clon.min(), clat.min(), clon.max(), clat.max()
dlon, dlat, delev = fetch_dem(W, S, E, N)            # real DEM (m)
dlat_a = dlat[::-1]; delev_a = delev[::-1, :]        # make lat ascending for interpn

ng = 130
gridlon = np.linspace(W, E, ng); gridlat = np.linspace(S, N, ng)
LON, LAT = np.meshgrid(gridlon, gridlat)
ELEV = interpn((dlat_a, dlon), delev_a, np.c_[LAT.ravel(), LON.ravel()],
               bounds_error=False, fill_value=None).reshape(LON.shape)
# risk field, then split the SAME terrain into complementary masks (no overlap -> no z-fighting)
RISK = griddata((clon, clat), risk, (LON, LAT), "linear")
RISK = np.where(np.isnan(RISK), griddata((clon, clat), risk, (LON, LAT), "nearest"), RISK)
mlat = math.radians(np.mean(gridlat))
def to_km(lon, lat):
    return (lon - W)*111.32*math.cos(mlat), (lat - S)*111.32
d, _ = cKDTree(np.c_[*to_km(clon, clat)]).query(np.c_[*[a.ravel() for a in to_km(LON, LAT)]])
paddock = (d <= 0.35).reshape(LON.shape)              # cells that are grassland paddock
ELEV_base = np.where(paddock, np.nan, ELEV)           # non-paddock terrain only
ELEV_pad = np.where(paddock, ELEV, np.nan)            # paddock terrain only (same z, no offset)
RISK_pad = np.where(paddock, RISK, np.nan)
XK, YK = to_km(LON, LAT)

plan = g.sort_values("n2o_risk", ascending=False).head(20); pcc = plan.geometry.centroid
pxx, pyy = to_km(pcc.x.to_numpy(), pcc.y.to_numpy())
pelev = interpn((dlat_a, dlon), delev_a, np.c_[pcc.y.to_numpy(), pcc.x.to_numpy()],
                bounds_error=False, fill_value=None)

terrain = go.Figure()
terrain.add_surface(x=XK, y=YK, z=ELEV_base, colorscale="Greys", showscale=False,
                    lighting=dict(ambient=0.6, diffuse=0.85, specular=0.1, roughness=0.95),
                    lightposition=dict(x=-100, y=200, z=800), hoverinfo="skip", name="terrain")
terrain.add_surface(x=XK, y=YK, z=ELEV_pad, surfacecolor=RISK_pad, colorscale="RdYlGn_r",
                    cmin=np.nanmin(RISK), cmax=np.nanmax(RISK), colorbar=dict(title="N₂O risk", len=0.55),
                    lighting=dict(ambient=0.85, diffuse=0.5), name="N₂O risk")
LICOR = dict(size=4, color="#111111", symbol="diamond",
             line=dict(color="white", width=1))
terrain.add_scatter3d(x=pxx, y=pyy, z=np.asarray(pelev) + 35, mode="markers", marker=LICOR,
                      name="top-20 LI-COR sites", hovertext=[f"risk {v:.2f}" for v in plan['n2o_risk']])
terrain.update_layout(title="N₂O risk draped on real terrain — 5,432 paddocks, Eifel (NRW)",
                      scene=dict(xaxis_title="x (km)", yaxis_title="y (km)", zaxis_title="elevation (m)",
                                 aspectratio=dict(x=1.5, y=1.2, z=0.45),
                                 camera=dict(eye=dict(x=1.5, y=-1.6, z=0.95))),
                      margin=dict(l=0, r=0, t=40, b=0), height=580, template="plotly_white")

# ======================================================= 1b) SATELLITE-TEXTURED TERRAIN
from fetch_dem import fetch_imagery
ilon, ilat, irgb = fetch_imagery(W, S, E, N)             # real ESRI World Imagery
MG = 200
slon = np.linspace(W, E, MG); slat = np.linspace(S, N, MG)
MLON, MLAT = np.meshgrid(slon, slat)
MELEV = interpn((dlat_a, dlon), delev_a, np.c_[MLAT.ravel(), MLON.ravel()],
                bounds_error=False, fill_value=None)
jx = np.clip(((MLON.ravel()-ilon[0])/(ilon[-1]-ilon[0])*(len(ilon)-1)).round().astype(int), 0, len(ilon)-1)
jy = np.clip(((MLAT.ravel()-ilat[0])/(ilat[-1]-ilat[0])*(len(ilat)-1)).round().astype(int), 0, len(ilat)-1)
vrgb = irgb[jy, jx]
vcolor = ["rgb(%d,%d,%d)" % (r, g, b) for r, g, b in vrgb]
mxk, myk = to_km(MLON.ravel(), MLAT.ravel())
qi = np.arange(MG*MG).reshape(MG, MG)
A = qi[:-1, :-1].ravel(); B = qi[:-1, 1:].ravel(); C = qi[1:, :-1].ravel(); D = qi[1:, 1:].ravel()
TI = np.concatenate([A, A]); TJ = np.concatenate([B, D]); TK = np.concatenate([D, C])
sat = go.Figure(go.Mesh3d(x=mxk, y=myk, z=MELEV, i=TI, j=TJ, k=TK, vertexcolor=vcolor,
                          flatshading=False, lighting=dict(ambient=0.95, diffuse=0.35, specular=0.05),
                          name="terrain", hoverinfo="skip"))
sat.add_scatter3d(x=pxx, y=pyy, z=np.asarray(pelev) + 40, mode="markers",
                  marker=dict(size=5, color="#ffd400", symbol="diamond",
                              line=dict(color="black", width=1)),
                  name="top-20 LI-COR sites", hovertext=[f"risk {v:.2f}" for v in plan['n2o_risk']])
sat.update_layout(title="Real satellite imagery draped on terrain — Eifel grassland, with LI-COR sites",
                  scene=dict(xaxis_title="x (km)", yaxis_title="y (km)", zaxis_title="elevation (m)",
                             aspectratio=dict(x=1.5, y=1.2, z=0.45),
                             camera=dict(eye=dict(x=1.5, y=-1.6, z=0.95))),
                  margin=dict(l=0, r=0, t=40, b=0), height=600, template="plotly_white")

# ======================================================= 2) 3D FLUX RIDGE (urine experiment)
n = pd.read_csv("data_raw/ukceh_organic_urine/data/SummerN2OFlux.csv")
n["Timestamp"] = pd.to_datetime(n["Timestamp"], dayfirst=True)
order = ([c for c in n if c.endswith("_Control")] + [c for c in n if "ArtUrine" in c]
         + [c for c in n if c.endswith("_Urine")])
mat = n.set_index("Timestamp")[order].resample("1D").mean()
mat = mat[mat.index <= "2017-10-05"].interpolate().dropna(how="all")
days = (mat.index - mat.index[0]).days.to_numpy()
Z = mat.to_numpy().T                      # chambers x days
ridge = go.Figure(go.Surface(z=Z, x=days, y=np.arange(len(order)), colorscale="Inferno",
                             colorbar=dict(title="N₂O flux<br>µg N m⁻² h⁻¹", len=0.6),
                             lighting=dict(ambient=0.5, diffuse=0.9, specular=0.3)))
ridge.update_layout(title="Real sheep-urine experiment — N₂O flux ridge (4 control · 4 artificial · 4 real urine)",
                    scene=dict(xaxis_title="days after application",
                               yaxis=dict(title="chamber", tickvals=[1.5, 5.5, 9.5],
                                          ticktext=["control", "artificial", "real urine"]),
                               zaxis_title="N₂O flux", aspectratio=dict(x=1.6, y=1, z=0.6),
                               camera=dict(eye=dict(x=1.9, y=1.6, z=1.0))),
                    margin=dict(l=0, r=0, t=40, b=0), height=540, template="plotly_white")

# ======================================================= 3) interactive sampling explorer
ur = [c for c in n if c.endswith("_Urine")]
d = n.set_index("Timestamp")[ur].mean(axis=1).resample("1D").mean()
d = d[d.index <= "2017-10-05"].interpolate().dropna()
DX = (d.index - d.index[0]).days.to_numpy(); DY = d.to_numpy()
rng = np.random.default_rng(3); N = len(DX)
hot = np.where((DX >= 47) & (DX <= 66))[0]; basea = np.where((DX < 47) | (DX > 66))[0]
sets = {"Random (36% error)": np.sort(rng.choice(N, 8, replace=False)),
        "Chase hot spots (46%)": np.sort(np.r_[rng.choice(hot, 6, 0), rng.choice(basea, 2, 0)]),
        "Stratified grid+risk (28%)": np.sort(np.unique(np.r_[np.linspace(0, N-1, 4).astype(int), rng.choice(hot, 3, 0)]))}
cols = {"Random (36% error)": "#888", "Chase hot spots (46%)": "#c0392b", "Stratified grid+risk (28%)": ACCENT}
samp = go.Figure()
samp.add_scatter(x=DX, y=DY, mode="lines", line=dict(color="#bbb", width=2), name="true N₂O (high-freq)")
for lab, idx in sets.items():
    samp.add_scatter(x=DX[idx], y=DY[idx], mode="markers", marker=dict(size=10, color=cols[lab]), name=lab)
    est = np.interp(DX, DX[idx], DY[idx])
    samp.add_scatter(x=DX, y=est, mode="lines", line=dict(color=cols[lab], dash="dash"),
                     name=lab+" — estimate", visible="legendonly")
samp.update_layout(title="Sampling-strategy explorer — same 8 field days, three ways to choose WHEN (Experiment 2)",
                   xaxis_title="days after urine application", yaxis_title="N₂O flux (µg N m⁻² h⁻¹)",
                   height=460, template="plotly_white", legend=dict(orientation="h", y=-0.25))

# ======================================================= assemble one HTML page
def div(fig, first=False):
    return fig.to_html(full_html=False, include_plotlyjs="cdn" if first else False,
                       config={"displaylogo": False})
PAGE = f"""<!doctype html><html><head><meta charset="utf-8">
<title>PastureGHG-OpenData — interactive 3D demo</title>
<style>
 body{{font-family:-apple-system,Segoe UI,Roboto,Arial,sans-serif;margin:0;color:#1a1a1a;background:#f6f8f7}}
 header{{background:{ACCENT};color:#fff;padding:26px 40px}}
 header h1{{margin:0;font-size:26px}} header p{{margin:6px 0 0;opacity:.9}}
 .card{{background:#fff;margin:22px auto;max-width:1100px;border-radius:12px;
        box-shadow:0 2px 14px rgba(0,0,0,.08);padding:14px 18px}}
 .card h2{{font-size:18px;color:{ACCENT};margin:6px 4px}}
 .card p.note{{color:#666;font-size:13px;margin:0 4px 8px}}
 footer{{max-width:1100px;margin:10px auto 40px;color:#777;font-size:12px;padding:0 18px}}
 .tip{{display:inline-block;background:#eef5f1;color:{ACCENT};border-radius:6px;padding:2px 8px;font-size:12px}}
</style></head><body>
<header><h1>Where &amp; when to measure pasture N₂O — interactive demo</h1>
<p>Built entirely on open data · drag to rotate the 3D scenes · all figures are real experiment output</p></header>
<div class="card"><h2>1 · Real satellite terrain — where to deploy LI-COR</h2>
<p class="note">Real ESRI satellite imagery draped on the real Eifel DEM (Mesh3d, per-vertex texture); yellow diamonds = the top-20 LI-COR sampling sites. <span class="tip">drag to rotate</span></p>{div(sat, True)}</div>
<div class="card"><h2>2 · N₂O risk on the same terrain</h2>
<p class="note">5,432 real grassland paddocks (EuroCrops) on the Eifel DEM. Terrain = elevation; colour = N₂O risk; the grey relief is non-paddock land. <span class="tip">drag to rotate</span></p>{div(terrain)}</div>
<div class="card"><h2>3 · The hot moment in 3D — real sheep-urine experiment</h2>
<p class="note">N₂O flux from 12 automated chambers (control / artificial / real urine), 8 measurements/day. The real-urine ridge is the September rainfall-driven pulse.</p>{div(ridge)}</div>
<div class="card"><h2>4 · Sampling-strategy explorer — when to measure</h2>
<p class="note">Same 8 field-campaign days, three strategies. Toggle the dashed “estimate” traces in the legend; mean cumulative errors are from Experiment 2.</p>{div(samp)}</div>
<footer>PastureGHG-OpenData · data: UKCEH (OGL), EuroCrops (CC BY-SA), SoilGrids (CC BY), NASA POWER ·
imagery © Esri World Imagery · terrain: AWS Terrain Tiles (Mapzen/SRTM) ·
reproducible: <code>python3 scripts/build_3d_demo.py</code></footer>
</body></html>"""
open(f"{OUT}/index.html", "w").write(PAGE)
# full-screen standalone exports (used by the rotating-video capture)
for fig, name in [(sat, "_sat_full"), (terrain, "_terrain_full"), (ridge, "_ridge_full")]:
    # hide axes for the rotating hero shots: removes the box/floor panes (no edge occlusion)
    # and the tick labels (no coordinate "jumping" as plotly re-orients them during rotation)
    fig.update_layout(title="", margin=dict(l=0, r=0, t=0, b=0),
                      scene=dict(xaxis=dict(visible=False), yaxis=dict(visible=False),
                                 zaxis=dict(visible=False)))
    fig.write_html(f"{OUT}/{name}.html", full_html=True, include_plotlyjs="cdn",
                   default_height="100vh", config={"staticPlot": False, "displayModeBar": False})
print(f"built {OUT}/index.html  ({len(PAGE)//1024} KB + CDN plotly) + standalone scenes")
