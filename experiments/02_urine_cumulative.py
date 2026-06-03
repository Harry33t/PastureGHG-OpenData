"""
Experiment 2 — How many field visits to estimate cumulative urine-patch N2O?

Real sheep-urine-patch N2O — the canonical management-driven hot-moment case.
Data: UKCEH organic-soil sheep urine, automated chambers ~3-hourly (8x/day),
real-urine treatment (4 chambers), 177 days from application (24/07/2017).
Licence: Open Government Licence.

The real-urine N2O hot moment is a DELAYED pulse in mid-September (~7 weeks after
application) — almost certainly rainfall/rewetting-driven. We treat the high-frequency
mean as ground truth, then ask: if you can only do K field campaigns, how well do you
estimate the CUMULATIVE emission, and do you catch the pulse — random vs fixed-interval
vs risk-guided (sample after rain / when warm), the way LI-COR campaigns are scheduled?

Estimator = the standard chamber practice: linear-interpolate flux between sampled days,
integrate. Risk uses ONLY weather known at decision time (antecedent rainfall + soil
temperature), never the flux.
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

B = "data_raw/ukceh_organic_urine/data"
OUT = "outputs"
RNG = np.random.default_rng(7)
N_MC = 2000
BUDGETS = [4, 6, 8, 10, 14, 20]      # number of field-campaign days

# --------------------------------------------------------------- real-urine N2O truth (daily)
n = pd.read_csv(f"{B}/SummerN2OFlux.csv")
n["Timestamp"] = pd.to_datetime(n["Timestamp"], dayfirst=True)
ur_cols = [c for c in n.columns if c.endswith("_Urine")]
n["flux"] = n[ur_cols].mean(axis=1)                       # mean across the 4 urine chambers
n = n.dropna(subset=["flux"]).sort_values("Timestamp")
# daily mean flux; keep the contiguous well-covered window (drop trailing monthly tail)
daily = (n.set_index("Timestamp")["flux"].resample("1D").mean())
daily = daily[daily.index <= "2017-10-05"]               # high-frequency monitoring window
daily = daily.interpolate("linear").dropna()             # fill the few missing days
days = (daily.index - daily.index[0]).days.to_numpy()
flux = daily.to_numpy(float)
N = len(flux)
truth_cum = np.trapezoid(flux, days)                         # ground-truth cumulative (ug N2O-N m-2 h-1 * day)
peak_thr = np.quantile(flux, 0.80)                       # hot-moment = top-20% flux days
print("urine N2O daily series: %d days, %s -> %s" % (N, daily.index[0].date(), daily.index[-1].date()))
print("cumulative truth=%.0f ; peak day flux=%.1f at day %d ; hot-moment days(top20%%)=%d"
      % (truth_cum, flux.max(), days[int(np.argmax(flux))], (flux >= peak_thr).sum()))

# --------------------------------------------------------------- weather covariates -> risk(day)
rain = pd.read_csv(f"{B}/Rainfall.csv")
rain["dt"] = pd.to_datetime(rain["Date_time"], dayfirst=True)
rain_daily = rain.set_index("dt")["Hourly_rain"].resample("1D").sum()
temp = pd.read_csv(f"{B}/SoilandAirTemp.csv")
temp["dt"] = pd.to_datetime(temp["Date_time"], dayfirst=True)
st_daily = temp.set_index("dt")["SoilTemp"].resample("1D").mean()

def zscore(x):
    x = np.asarray(x, float); s = np.nanstd(x)
    return (x - np.nanmean(x)) / s if s > 0 else np.zeros_like(x)

ante_rain = np.array([rain_daily.reindex(
    pd.date_range(d - pd.Timedelta(days=3), d)).sum() for d in daily.index])  # 3-day antecedent rain
soilt = st_daily.reindex(daily.index).interpolate().to_numpy(float)
risk = np.nan_to_num(zscore(ante_rain) + 0.5 * zscore(soilt))
print("risk(weather) vs N2O-flux correlation: r=%.3f  (rewetting+temp drivers)"
      % np.corrcoef(risk, flux)[0, 1])

# --------------------------------------------------------------- estimator + strategies
def cum_from_samples(idx):
    """Linear-interpolate flux from sampled days across the full grid, integrate."""
    idx = np.sort(np.unique(idx))
    est = np.interp(days, days[idx], flux[idx])
    return np.trapezoid(est, days)

def sel_prob(r):
    p = np.exp(0.9 * r); return p / p.sum()

def evaluate(strategy, budget):
    errs, caps = [], []
    p = sel_prob(risk)
    reps = N_MC if strategy in ("random", "risk", "stratified") else max(1, N // budget)
    for j in range(reps):
        if strategy == "random":
            idx = RNG.choice(N, size=budget, replace=False)
        elif strategy == "fixed":
            idx = np.unique(np.clip(np.linspace(0, N - 1, budget).astype(int) + j % 2, 0, N - 1))
        elif strategy == "risk":                       # pure risk clustering
            idx = RNG.choice(N, size=budget, replace=False, p=p)
        else:                                          # stratified: even grid + risk-targeted extras
            nbase = max(2, budget // 2)
            base = np.unique(np.linspace(0, N - 1, nbase).astype(int))
            rest = np.setdiff1d(np.arange(N), base)
            pr = p[rest] / p[rest].sum()
            extra = RNG.choice(rest, size=min(budget - len(base), len(rest)), replace=False, p=pr)
            idx = np.concatenate([base, extra])
        errs.append(abs(cum_from_samples(idx) - truth_cum) / truth_cum * 100)
        caps.append(np.any(flux[idx] >= peak_thr))
    return np.mean(errs), np.mean(caps)

STRATS = ["random", "fixed", "risk", "stratified"]
rows = []
for b in BUDGETS:
    if b >= N:
        continue
    for s in STRATS:
        e, c = evaluate(s, b)
        rows.append(dict(budget=b, strategy=s, cum_error_pct=e, hotmoment_capture=c))
res = pd.DataFrame(rows)
res.to_csv(f"{OUT}/urine_cumulative_results.csv", index=False)

pe = res.pivot(index="budget", columns="strategy", values="cum_error_pct")[STRATS]
pc = res.pivot(index="budget", columns="strategy", values="hotmoment_capture")[STRATS]
print("\n=== cumulative-emission error (%) vs number of field-campaign days ===")
print(pe.round(1).to_string())
print("\n=== probability of catching the N2O hot moment (top-20% days) ===")
print(pc.round(3).to_string())

# --------------------------------------------------------------- figure
fig, ax = plt.subplots(1, 3, figsize=(15, 4.3))
ax[0].plot(daily.index, flux, color="#444", lw=1.2)
ax[0].fill_between(daily.index, flux, where=(flux >= peak_thr), color="#d62728", alpha=.4,
                   label="hot moment (top 20%)")
ax[0].set(title="Real sheep-urine N2O (UKCEH organic soil)",
          ylabel="N2O-N flux (ug m$^{-2}$ h$^{-1}$)"); ax[0].legend(fontsize=8); ax[0].grid(alpha=.3)
col = {"random": "#888", "fixed": "#1f77b4", "risk": "#ff7f0e", "stratified": "#2ca02c"}
lab = {"random": "Random", "fixed": "Fixed interval", "risk": "Risk (pure clustering)", "stratified": "Stratified (grid+risk)"}
for s in STRATS:
    ax[1].plot(pe.index, pe[s], "o-", color=col[s], label=lab[s])
    ax[2].plot(pc.index, pc[s], "o-", color=col[s], label=lab[s])
ax[1].set(title="Cumulative-emission error", xlabel="field-campaign days", ylabel="abs. error (%)")
ax[2].set(title="Hot-moment capture", xlabel="field-campaign days", ylabel="P(catch the pulse)")
for a in (ax[1], ax[2]):
    a.grid(alpha=.3); a.legend(fontsize=8)
fig.suptitle("Experiment 2 — Sampling strategy for cumulative urine-patch N2O (UKCEH, real data)", fontsize=12)
fig.tight_layout()
fig.savefig(f"{OUT}/urine_cumulative_comparison.png", dpi=140)
print(f"\nsaved -> {OUT}/urine_cumulative_comparison.png and urine_cumulative_results.csv")
