"""
Experiment 4 — Paddock-scale N2O risk map: WHERE to deploy LI-COR.

Complements Experiments 1-3 (WHEN to sample) with a spatial prioritisation over REAL
grassland parcels, using only open data:
  - EuroCrops NRW (real permanent-grassland field boundaries, CC BY-SA 4.0)
  - SoilGrids 250m (clay = drainage/denitrification proxy; nitrogen = substrate; CC BY 4.0)
  - NASA POWER daily climate (seasonal rewetting context; free)

This is risk STRATIFICATION, not calibrated emission prediction. The score is a transparent,
agronomically-motivated rule (poor drainage + high soil N + a wet/rewetting season raise
denitrification N2O risk), the same logic validated temporally in Experiments 1-3.
Transfers directly to NZ paddocks (swap EuroCrops for Massey/LIC paddock boundaries).
"""
import os, requests, numpy as np, pandas as pd, geopandas as gpd, rasterio
from rasterio.io import MemoryFile
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "outputs"
SG_DIR = "data_raw/soilgrids_aoi"
os.makedirs(SG_DIR, exist_ok=True)
aoi = gpd.read_parquet("data_raw/eurocrops_nrw/aoi_grassland.parquet")
W, S, E, N = aoi.total_bounds
W, S, E, N = W - 0.01, S - 0.01, E + 0.01, N + 0.01
print("AOI: %d grassland paddocks, bbox=[%.3f,%.3f,%.3f,%.3f]" % (len(aoi), W, S, E, N))

# ---------------------------------------------------------------- SoilGrids WCS (cached)
def soilgrids(prop, depth="0-5cm"):
    path = f"{SG_DIR}/{prop}_{depth}.tif"
    if not os.path.exists(path):
        r = requests.get(f"https://maps.isric.org/mapserv?map=/map/{prop}.map",
                         params={"SERVICE": "WCS", "VERSION": "2.0.1", "REQUEST": "GetCoverage",
                                 "COVERAGEID": f"{prop}_{depth}_mean", "FORMAT": "GEOTIFF_INT16",
                                 "SUBSET": [f"long({W},{E})", f"lat({S},{N})"],
                                 "SUBSETTINGCRS": "http://www.opengis.net/def/crs/EPSG/0/4326",
                                 "OUTPUTCRS": "http://www.opengis.net/def/crs/EPSG/0/4326"},
                         timeout=90)
        open(path, "wb").write(r.content)
    return path

def sample_at_centroids(path, pts):
    with rasterio.open(path) as ds:
        nod = ds.nodata
        vals = np.array([v[0] for v in ds.sample([(p.x, p.y) for p in pts])], float)
    vals[vals == nod] = np.nan
    return vals

cent = aoi.geometry.centroid
clay = sample_at_centroids(soilgrids("clay"), cent)        # g/kg
nitro = sample_at_centroids(soilgrids("nitrogen"), cent)   # cg/kg
print("clay g/kg: median=%.0f  nitrogen cg/kg: median=%.0f  (NaN: clay=%d nitro=%d)"
      % (np.nanmedian(clay), np.nanmedian(nitro), np.isnan(clay).sum(), np.isnan(nitro).sum()))

# ---------------------------------------------------------------- NASA POWER seasonal rewetting context
cx, cy = (W + E) / 2, (S + N) / 2
pr = requests.get("https://power.larc.nasa.gov/api/temporal/daily/point",
                  params={"parameters": "PRECTOTCORR,T2M", "community": "AG",
                          "longitude": round(cx, 3), "latitude": round(cy, 3),
                          "start": "20210401", "end": "20210930", "format": "JSON"}, timeout=60).json()
rain = pd.Series(pr["properties"]["parameter"]["PRECTOTCORR"]).astype(float)
rain.index = pd.to_datetime(rain.index, format="%Y%m%d")
# count rewetting events: a dry spell (>=5 days <1mm) immediately followed by a wet day (>=10mm)
dry = (rain < 1.0).rolling(5).sum().shift(1) >= 5
rewet_events = int(((rain >= 10) & dry).sum())
season_wetness = float((rain >= 1).mean())   # fraction of wet days
print("season Apr-Sep 2021: total rain=%.0f mm, wet-day frac=%.2f, rewetting events=%d"
      % (rain.sum(), season_wetness, rewet_events))

# ---------------------------------------------------------------- transparent risk score
def z(x):
    return (x - np.nanmean(x)) / np.nanstd(x)

soil_denit = z(clay)                     # poorer drainage -> anaerobic -> denitrification
substrate = z(nitro)                     # more soil N -> more N2O substrate
# season modifier: a wet/rewetting season scales the whole AOI's denitrification risk up
season_mod = 1.0 + 0.5 * np.tanh((rewet_events - 2) / 3) + 0.3 * (season_wetness - 0.5)
risk = (0.55 * soil_denit + 0.45 * substrate) * season_mod
aoi["clay_gkg"] = clay
aoi["nitrogen_cgkg"] = nitro
aoi["n2o_risk"] = risk
aoi = aoi.dropna(subset=["n2o_risk"]).reset_index(drop=True)
# tiers
q = aoi["n2o_risk"].quantile([1/3, 2/3]).values
aoi["risk_tier"] = np.where(aoi.n2o_risk >= q[1], "high",
                     np.where(aoi.n2o_risk >= q[0], "medium", "low"))
print("risk tiers:", aoi.risk_tier.value_counts().to_dict())

# ---------------------------------------------------------------- sampling-priority table (LI-COR plan)
plan = (aoi.sort_values("n2o_risk", ascending=False).head(20).copy())
plan["lon"] = plan.geometry.centroid.x.round(5)
plan["lat"] = plan.geometry.centroid.y.round(5)
plan["reason"] = ("clay=" + plan.clay_gkg.round(0).astype(int).astype(str) + "g/kg, N="
                  + plan.nitrogen_cgkg.round(0).astype(int).astype(str) + "cg/kg")
plan[["ID", "lon", "lat", "AREA_HA", "clay_gkg", "nitrogen_cgkg", "n2o_risk", "risk_tier", "reason"]] \
    .to_csv(f"{OUT}/sampling_plan_parcels.csv", index=False)
aoi[["ID", "AREA_HA", "clay_gkg", "nitrogen_cgkg", "n2o_risk", "risk_tier", "geometry"]] \
    .to_parquet(f"{OUT}/parcel_risk_scores.parquet")

# ---------------------------------------------------------------- figure
fig, ax = plt.subplots(1, 2, figsize=(13, 6))
aoi.plot(column="n2o_risk", cmap="RdYlGn_r", legend=True, ax=ax[0], linewidth=0,
         legend_kwds={"label": "N2O risk score", "shrink": .6})
ax[0].set_title("Paddock-scale N2O risk — Eifel grassland (EuroCrops + SoilGrids + climate)")
top = plan
ax[0].scatter(top.lon, top.lat, s=18, facecolor="none", edgecolor="black", linewidth=1.1,
              label="top-20 LI-COR sites")
ax[0].legend(fontsize=8, loc="upper right"); ax[0].set_xlabel("lon"); ax[0].set_ylabel("lat")
cols = {"high": "#d62728", "medium": "#ff7f0e", "low": "#2ca02c"}
for t in ["high", "medium", "low"]:
    aoi[aoi.risk_tier == t].plot(ax=ax[1], color=cols[t], linewidth=0, label=f"{t} ({(aoi.risk_tier==t).sum()})")
ax[1].set_title("Sampling-priority tiers"); ax[1].legend(fontsize=9); ax[1].set_xlabel("lon")
fig.tight_layout()
fig.savefig(f"{OUT}/parcel_risk_map.png", dpi=140)
print(f"\nsaved -> {OUT}/parcel_risk_map.png, sampling_plan_parcels.csv, parcel_risk_scores.parquet")
