"""Explore the Harris/Kaserstatt automatic-chamber N2O series and met data.
Goal: understand temporal spacing/gaps before designing the resampling experiment.
"""
import pandas as pd
import numpy as np

RAW = "data_raw/harris_kaserstatt"

# --- automatic-chamber fluxes: N2O block is cols 0-4, CH4 block has its OWN datetime col 5
aut = pd.read_csv(f"{RAW}/N2OCH4_aut.csv")
aut.columns = [c.strip() for c in aut.columns]
print("aut columns:", list(aut.columns))

n2o = aut.iloc[:, 0:5].copy()
n2o.columns = ["datetime", "N2O_control", "N2O_control_sd", "N2O_fert", "N2O_fert_sd"]
n2o["datetime"] = pd.to_datetime(n2o["datetime"].astype(str).str.strip())
for c in ["N2O_control", "N2O_control_sd", "N2O_fert", "N2O_fert_sd"]:
    n2o[c] = pd.to_numeric(n2o[c], errors="coerce")
n2o = n2o.dropna(subset=["datetime"]).sort_values("datetime").reset_index(drop=True)

print("\n=== N2O automatic-chamber series ===")
print("rows:", len(n2o))
print("span:", n2o.datetime.min(), "->", n2o.datetime.max())
dt = n2o.datetime.diff().dropna().dt.total_seconds() / 3600.0
print("time-step hours: median=%.2f  min=%.2f  max=%.2f" % (dt.median(), dt.min(), dt.max()))
print("gaps > 6h:", int((dt > 6).sum()), " gaps > 24h:", int((dt > 24).sum()))
# show the big gaps -> are there separate campaigns?
big = n2o.datetime[1:][dt.values > 24]
print("gap-start datetimes (>24h):")
for d in big.head(20):
    print("   ", d)
print("\nN2O_fert stats (nmol m-2 s-1): min=%.3f max=%.3f mean=%.3f" %
      (n2o.N2O_fert.min(), n2o.N2O_fert.max(), n2o.N2O_fert.mean()))
print("N2O_fert NaNs:", int(n2o.N2O_fert.isna().sum()), " N2O_control NaNs:", int(n2o.N2O_control.isna().sum()))
print("top 8 fert flux rows:")
print(n2o.nlargest(8, "N2O_fert")[["datetime", "N2O_control", "N2O_fert"]].to_string(index=False))

# segment into campaigns by >24h gaps
seg = (n2o.datetime.diff().dt.total_seconds() / 3600.0 > 24).cumsum()
print("\n=== campaign segments (split at >24h gaps) ===")
for s, g in n2o.groupby(seg):
    span_h = (g.datetime.max() - g.datetime.min()).total_seconds() / 3600.0
    fmax = g.N2O_fert.max()
    print("seg %d: %s -> %s | %3d pts | %6.1f h | fert_max=%.2f" %
          (s, g.datetime.min(), g.datetime.max(), len(g), span_h, fmax))

# --- met data spacing
met = pd.read_csv(f"{RAW}/metdata.csv")
met.columns = [c.strip().strip('"') for c in met.columns]
met["datetime"] = pd.to_datetime(met["datetime"].astype(str).str.strip(),
                                 format="%d/%m/%y %H:%M:%S", errors="coerce")
met = met.dropna(subset=["datetime"]).sort_values("datetime")
print("\n=== met data ===")
print("rows:", len(met), "span:", met.datetime.min(), "->", met.datetime.max())
mdt = met.datetime.diff().dropna().dt.total_seconds() / 60.0
print("met step minutes: median=%.1f" % mdt.median())
print("met columns sample:", [c for c in met.columns if "SWC" in c or "Precip" in c or "T 5" in c])
