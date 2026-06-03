"""
Experiment 1 — Risk-guided vs random vs fixed-interval sampling.

Question: given a high-frequency N2O flux "truth" series, how well can a small
number of field samples reconstruct the period-integrated emission, and does
choosing WHEN to sample from weather covariates (risk-guided) beat blind
random / fixed-interval sampling?

Ground truth: Harris/Kaserstatt automatic-chamber N2O (~2-hourly), CC BY 4.0.
The series is bursty (8 measurement campaigns); we run the experiment WITHIN each
campaign and aggregate. Risk score uses ONLY meteorological covariates known at
decision time (soil moisture, recent rainfall, soil temperature) — never the flux
itself — so the comparison is not circular.

Honesty note: Kaserstatt is a low-N2O alpine meadow. The point here is the METHOD
and an honest measurement of whether moisture/rewetting-guided sampling helps at
this site. The same pipeline transfers to Easter Bush EC N2O / UKCEH urine patches
where hot moments are stronger.
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAW = "data_raw/harris_kaserstatt"
OUT = "outputs"
RNG = np.random.default_rng(42)
N_MC = 1000            # Monte-Carlo repeats for stochastic strategies
BUDGETS = [3, 4, 5, 6, 8, 10]   # samples per campaign

# ----------------------------------------------------------------------------- load N2O
aut = pd.read_csv(f"{RAW}/N2OCH4_aut.csv")
aut.columns = [c.strip() for c in aut.columns]
n2o = aut.iloc[:, 0:5].copy()
n2o.columns = ["datetime", "control", "control_sd", "fert", "fert_sd"]
n2o["datetime"] = pd.to_datetime(n2o["datetime"].astype(str).str.strip())
for c in ["control", "fert"]:
    n2o[c] = pd.to_numeric(n2o[c], errors="coerce")
n2o = n2o.dropna(subset=["datetime"]).sort_values("datetime").reset_index(drop=True)
n2o["seg"] = (n2o.datetime.diff().dt.total_seconds() / 3600.0 > 24).cumsum()

# ----------------------------------------------------------------------------- load met (meadow site = 2)
met = pd.read_csv(f"{RAW}/metdata.csv", low_memory=False)
met.columns = [c.strip().strip('"') for c in met.columns]
met["datetime"] = pd.to_datetime(met["datetime"].astype(str).str.strip(),
                                 dayfirst=True, errors="coerce")
site_col = [c for c in met.columns if "site" in c.lower()][0]
met[site_col] = pd.to_numeric(met[site_col], errors="coerce")
met = met[met[site_col] == 2].dropna(subset=["datetime"]).sort_values("datetime")
for c in ["SWC 5 cm (%)", "Precip TOT (mm)", "T 5 cm (C)"]:
    met[c] = pd.to_numeric(met[c], errors="coerce")
met = met.set_index("datetime")

# rolling rainfall (last 24h) and antecedent dryness (rain in the 24-48h before) -> rewetting
precip = met["Precip TOT (mm)"].fillna(0.0)
met["rain_24h"] = precip.rolling("24h").sum()
met["rain_prev"] = precip.rolling("48h").sum() - met["rain_24h"]   # rain 24-48h ago
met["rewetting"] = met["rain_24h"] * (met["rain_prev"] < 1.0)      # rain now, dry before

for c in ["soil CO2 10 cm (ppm)", "T surface (C)"]:
    met[c] = pd.to_numeric(met[c], errors="coerce")

def covariates_at(ts):
    """Nearest met record within 1h of a flux timestamp."""
    idx = met.index.get_indexer([ts], method="nearest")[0]
    row = met.iloc[idx]
    if abs((met.index[idx] - ts).total_seconds()) > 3600:
        return None
    return row[["SWC 5 cm (%)", "T 5 cm (C)", "T surface (C)", "Precip TOT (mm)",
                "rain_24h", "rewetting"]]

def zscore(x):
    x = np.asarray(x, float)
    s = np.nanstd(x)
    return (x - np.nanmean(x)) / s if s > 0 else np.zeros_like(x)

# ----------------------------------------------------------------------------- strategies
def est_mean(values):
    return np.nanmean(values)

def sel_prob(risk):
    """Selection probability from a risk score: softmax keeps all p>0 (bounded IPW weights)."""
    p = np.exp(0.8 * risk)
    return p / p.sum()

def run_campaign(flux, risks, budget):
    """risks: dict name->array. Return strategy -> (abs_error, peak_captured).
    Risk arms report BOTH the naive mean and the inverse-probability (Hajek) estimate."""
    n = len(flux)
    truth = np.nanmean(flux)
    peak_idx = int(np.nanargmax(flux))               # the campaign's hot point
    out = {}

    errs, caps = [], []                              # Random
    for _ in range(N_MC):
        pick = RNG.choice(n, size=budget, replace=False)
        errs.append(abs(est_mean(flux[pick]) - truth)); caps.append(peak_idx in pick)
    out["random"] = (np.mean(errs), np.mean(caps))

    errs, caps = [], []                              # Fixed interval, averaged over phase
    step = n / budget
    for off in range(int(np.ceil(step))):
        pick = np.unique(np.clip((off + step * np.arange(budget)).astype(int), 0, n - 1))
        errs.append(abs(est_mean(flux[pick]) - truth)); caps.append(peak_idx in pick)
    out["fixed"] = (np.mean(errs), np.mean(caps))

    for name, risk in risks.items():                 # Risk-guided (no look-ahead at flux)
        p = sel_prob(risk)
        e_naive, e_ipw, caps = [], [], []
        for _ in range(N_MC):
            pick = RNG.choice(n, size=budget, replace=False, p=p)
            w = 1.0 / p[pick]                         # Hajek inverse-probability weights
            e_naive.append(abs(est_mean(flux[pick]) - truth))
            e_ipw.append(abs(np.sum(w * flux[pick]) / np.sum(w) - truth))
            caps.append(peak_idx in pick)
        out[name] = (np.mean(e_naive), np.mean(caps))
        out[name + "_ipw"] = (np.mean(e_ipw), np.mean(caps))
    return out, truth

# ----------------------------------------------------------------------------- main loop
def mkrisk(arr):
    return np.nan_to_num(np.asarray(arr, float), nan=0.0)

records = []
corr = {"risk_moisture": [], "risk_rain": []}
for treat in ["control", "fert"]:
    for seg, g in n2o.groupby("seg"):
        g = g.dropna(subset=[treat])
        if len(g) < 12:               # need enough points to subsample meaningfully
            continue
        flux = g[treat].to_numpy(float)
        cov = [covariates_at(ts) for ts in g.datetime]
        keep = [i for i, c in enumerate(cov) if c is not None]
        if len(keep) < 12:
            continue
        flux = flux[keep]
        C = pd.DataFrame([cov[i].to_dict() for i in keep])
        # variant A: a-priori "textbook" guess — soil moisture + rewetting (24h rolling)
        risk_moisture = mkrisk(zscore(C["SWC 5 cm (%)"]) + zscore(C["rain_24h"])
                               + zscore(C["rewetting"]))
        # variant B: data-identified drivers — rainfall pulse + soil-surface temperature
        risk_rain = mkrisk(zscore(C["Precip TOT (mm)"]) + 0.5 * zscore(C["T surface (C)"]))
        risks = {"risk_moisture": risk_moisture, "risk_rain": risk_rain}
        for name, r in risks.items():
            if np.nanstd(flux) > 0 and np.nanstd(r) > 0:
                corr[name].append(np.corrcoef(r, flux)[0, 1])
        for b in BUDGETS:
            if b >= len(flux):
                continue
            res, truth = run_campaign(flux, risks, b)
            for strat, (err, cap) in res.items():
                records.append(dict(treatment=treat, seg=int(seg), n=len(flux),
                                    budget=b, strategy=strat,
                                    abs_error=err, peak_capture=cap, truth_mean=truth))

df = pd.DataFrame(records)
df.to_csv(f"{OUT}/sampling_strategy_results.csv", index=False)

# ----------------------------------------------------------------------------- summary
order = ["random", "fixed", "risk_rain", "risk_rain_ipw"]
print("=== weather-risk vs N2O-flux correlation across campaigns (transparency) ===")
print("  risk_moisture (SWC + rewetting, a-priori guess): mean r = %+.3f" % np.nanmean(corr["risk_moisture"]))
print("  risk_rain     (rainfall pulse + soil T, data-led): mean r = %+.3f" % np.nanmean(corr["risk_rain"]))

summ = (df.groupby(["budget", "strategy"])
          .agg(abs_error=("abs_error", "mean"),
               peak_capture=("peak_capture", "mean"))
          .reset_index())
print("\n=== mean absolute error in campaign-mean N2O flux (nmol m-2 s-1) ===")
piv_e = summ.pivot(index="budget", columns="strategy", values="abs_error")[order]
print(piv_e.round(4).to_string())
print("\n=== probability of capturing the campaign peak point ===")
piv_c = summ.pivot(index="budget", columns="strategy", values="peak_capture")[order]
print(piv_c.round(3).to_string())

# ----------------------------------------------------------------------------- figure
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
colors = {"random": "#888888", "fixed": "#1f77b4", "risk_rain": "#ff7f0e", "risk_rain_ipw": "#d62728"}
labels = {"random": "Random", "fixed": "Fixed interval",
          "risk_rain": "Risk-guided, naive mean (biased)",
          "risk_rain_ipw": "Risk-guided + IPW correction"}
for s in order:
    ax[0].plot(piv_e.index, piv_e[s], "o-", color=colors[s], label=labels[s])
    ax[1].plot(piv_c.index, piv_c[s], "o-", color=colors[s], label=labels[s])
ax[0].set(xlabel="samples per campaign", ylabel="abs. error in mean N2O flux\n(nmol m$^{-2}$ s$^{-1}$)",
          title="Estimation error vs sampling effort")
ax[1].set(xlabel="samples per campaign", ylabel="P(capture campaign peak)",
          title="Hot-point capture vs sampling effort")
for a in ax:
    a.grid(alpha=0.3); a.legend(fontsize=8)
fig.suptitle("Risk-guided vs random vs fixed sampling — Harris/Kaserstatt N2O (proof-of-concept)",
             fontsize=11)
fig.tight_layout()
fig.savefig(f"{OUT}/sampling_strategy_comparison.png", dpi=140)
print(f"\nsaved -> {OUT}/sampling_strategy_comparison.png and sampling_strategy_results.csv")
