"""
Experiment 3 (flagship) — Season-cumulative N2O from a CONTINUOUS series.

Data: Easter Bush, Scotland — half-hourly eddy-covariance N2O over an intensively
grazed/fertilised grassland, 27/03–26/09/2012 (~6 months CONTINUOUS, no campaign gaps).
Licence: Open Government Licence.

This is the version Experiments 1–2 could not do: a genuine continuous season, so the
"how many field campaigns to estimate the SEASON-CUMULATIVE N2O" question is asked without
any campaign-gap caveat. Regime here = episodic daily spikes (fertiliser/rain driven),
intermediate between Harris (short spikes) and the UKCEH urine sustained pulse.

Cleaning: drop the -9999 sentinel (15% of half-hours), clip half-hourly fluxes to [p1,p99]
to tame EC noise, aggregate to a robust daily mean. Risk uses only weather (antecedent
rainfall + soil temperature). Same four strategies and estimator as Experiment 2.
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

B = "data_raw/easter_bush/data"
OUT = "outputs"
RNG = np.random.default_rng(11)
N_MC = 2000
BUDGETS = [6, 8, 10, 14, 20, 28]

# --------------------------------------------------------------- continuous daily N2O truth
d = pd.read_csv(f"{B}/Easter_Bush_EddyC_Tillage_2012.csv")
d["dt"] = pd.to_datetime(d["date"] + " " + d["time"], dayfirst=True, errors="coerce")
f = pd.to_numeric(d["n2o_flux"], errors="coerce")
f[f <= -9990] = np.nan                                   # remove missing-data sentinel
s = pd.Series(f.values, index=d["dt"]).dropna().sort_index()
s = s.clip(s.quantile(0.01), s.quantile(0.99))           # tame EC half-hourly noise
daily = s.resample("1D").mean().interpolate("linear").dropna()
days = (daily.index - daily.index[0]).days.to_numpy()
flux = daily.to_numpy(float)
N = len(flux)
truth_cum = np.trapezoid(flux, days)
peak_thr = np.quantile(flux, 0.80)
print("Easter Bush daily N2O: %d days, %s -> %s" % (N, daily.index[0].date(), daily.index[-1].date()))
print("cumulative truth=%.4f ; peak=%.5f on %s ; hot-moment days(top20%%)=%d"
      % (truth_cum, flux.max(), daily.index[int(np.argmax(flux))].date(), (flux >= peak_thr).sum()))

# --------------------------------------------------------------- weather covariates -> risk(day)
met = pd.read_csv(f"{B}/Easter_Bush_Met_Tillage_2012.csv")
met["dt"] = pd.to_datetime(met["Date"] + " " + met["Time"], dayfirst=True, errors="coerce")
rain_daily = met.set_index("dt")["Rainfall"].resample("1D").sum()
st_daily = met.set_index("dt")["Soil_Temperature"].resample("1D").mean()

def zscore(x):
    x = np.asarray(x, float); sd = np.nanstd(x)
    return (x - np.nanmean(x)) / sd if sd > 0 else np.zeros_like(x)

ante_rain = np.array([rain_daily.reindex(
    pd.date_range(dt - pd.Timedelta(days=3), dt)).sum() for dt in daily.index])
soilt = st_daily.reindex(daily.index).interpolate().to_numpy(float)
risk = np.nan_to_num(zscore(ante_rain) + 0.5 * zscore(soilt))
print("risk(weather) vs N2O-flux correlation: r=%.3f" % np.corrcoef(risk, flux)[0, 1])

# --------------------------------------------------------------- estimator + strategies
def cum_from_samples(idx):
    idx = np.sort(np.unique(idx))
    return np.trapezoid(np.interp(days, days[idx], flux[idx]), days)

def sel_prob(r):
    p = np.exp(0.9 * r); return p / p.sum()

def _err_cap(idx):
    return abs(cum_from_samples(idx) - truth_cum) / truth_cum * 100, bool(np.any(flux[idx] >= peak_thr))

def evaluate(strategy, budget):
    """Returns (mean_error, mean_capture, p95_error). All strategies averaged over many
    realisations so a single phase/draw cannot dominate (fixed = all phase offsets)."""
    p = sel_prob(risk)
    errs, caps = [], []
    if strategy == "fixed":
        step = N / budget
        for off in range(int(np.ceil(step))):            # average over EVERY phase offset
            idx = np.unique(np.clip((off + step * np.arange(budget)).astype(int), 0, N - 1))
            e, c = _err_cap(idx); errs.append(e); caps.append(c)
    else:
        for _ in range(N_MC):
            if strategy == "random":
                idx = RNG.choice(N, size=budget, replace=False)
            elif strategy == "risk":
                idx = RNG.choice(N, size=budget, replace=False, p=p)
            else:                                        # stratified: phase-randomised grid + risk extras
                nbase = max(2, budget // 2)
                off = RNG.integers(0, max(1, N // nbase))
                base = np.unique(np.clip(off + np.linspace(0, N - 1, nbase).astype(int), 0, N - 1))
                rest = np.setdiff1d(np.arange(N), base)
                pr = p[rest] / p[rest].sum()
                extra = RNG.choice(rest, size=min(budget - len(base), len(rest)), replace=False, p=pr)
                idx = np.concatenate([base, extra])
            e, c = _err_cap(idx); errs.append(e); caps.append(c)
    return np.mean(errs), np.mean(caps), np.percentile(errs, 95)

STRATS = ["random", "fixed", "risk", "stratified"]
rows = []
for b in BUDGETS:
    if b >= N:
        continue
    for s in STRATS:
        e, c, e95 = evaluate(s, b)
        rows.append(dict(budget=b, strategy=s, cum_error_pct=e, hotmoment_capture=c, cum_error_p95=e95))
res = pd.DataFrame(rows)
res.to_csv(f"{OUT}/easter_bush_season_results.csv", index=False)
pe = res.pivot(index="budget", columns="strategy", values="cum_error_pct")[STRATS]
pc = res.pivot(index="budget", columns="strategy", values="hotmoment_capture")[STRATS]
p95 = res.pivot(index="budget", columns="strategy", values="cum_error_p95")[STRATS]
print("\n=== season-cumulative error (%) — mean over realisations ===")
print(pe.round(1).to_string())
print("\n=== season-cumulative error (%) — 95th percentile (worst-case / aliasing risk) ===")
print(p95.round(1).to_string())
print("\n=== probability of catching a hot-moment day (top-20%) ===")
print(pc.round(3).to_string())

# --------------------------------------------------------------- figure
fig, ax = plt.subplots(1, 3, figsize=(15, 4.3))
ax[0].plot(daily.index, flux, color="#444", lw=1)
ax[0].fill_between(daily.index, flux, where=(flux >= peak_thr), color="#d62728", alpha=.4,
                   label="hot moment (top 20%)")
ax[0].set(title="Easter Bush continuous EC N2O (2012)",
          ylabel="N2O flux (daily mean)"); ax[0].legend(fontsize=8); ax[0].grid(alpha=.3)
col = {"random": "#888", "fixed": "#1f77b4", "risk": "#ff7f0e", "stratified": "#2ca02c"}
lab = {"random": "Random", "fixed": "Fixed interval", "risk": "Risk (pure clustering)",
       "stratified": "Stratified (grid+risk)"}
for s in STRATS:
    ax[1].plot(pe.index, pe[s], "o-", color=col[s], label=lab[s])
    ax[2].plot(pc.index, pc[s], "o-", color=col[s], label=lab[s])
ax[1].set(title="Season-cumulative error", xlabel="field-campaign days", ylabel="abs. error (%)")
ax[2].set(title="Hot-moment capture", xlabel="field-campaign days", ylabel="P(catch a pulse)")
for a in (ax[1], ax[2]):
    a.grid(alpha=.3); a.legend(fontsize=8)
fig.suptitle("Experiment 3 — Sampling strategy for season-cumulative N2O (Easter Bush continuous EC)", fontsize=12)
fig.tight_layout()
fig.savefig(f"{OUT}/easter_bush_season_comparison.png", dpi=140)
print(f"\nsaved -> {OUT}/easter_bush_season_comparison.png and easter_bush_season_results.csv")
