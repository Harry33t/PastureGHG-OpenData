# Experiment 3 (flagship) — Season-cumulative N₂O from a continuous series

**Data:** Easter Bush, Scotland — **half-hourly eddy-covariance N₂O**, intensively grazed/
fertilised grassland, 27/03–19/09/2012 (~6 months **continuous**, no campaign gaps), OGL.
**Script:** `experiments/03_easter_bush_season.py` · **Outputs:** `outputs/easter_bush_season_comparison.png`, `easter_bush_season_results.csv`

This is the version Experiments 1–2 could not do: a genuine continuous season, so
"how many field campaigns to estimate the **season-cumulative** N₂O" is asked with no
campaign-gap caveat. Cleaning: drop the −9999 sentinel (15% of half-hours), clip half-hourly
fluxes to [p1, p99] to tame EC noise, aggregate to a robust daily mean (162 days + interpolation).

## Regime here: episodic spikes, NOT weather-predictable
The series is dominated by a few sharp daily spikes (1 June, 10 Aug — fertiliser/rain events).
Crucially, **weather risk has essentially no signal: r = 0.04** between antecedent-rain+soil-temp
and the flux. The big June spike is a management (fertiliser) event, not a rewetting event.

## Findings
**1. With no driver signal, no timing strategy beats even coverage; pure hot-spot chasing is worst.**
Mean season-cumulative error (averaged over all sampling realisations):

| field-campaign days | random | fixed | risk (pure) | stratified |
|---|---|---|---|---|
| 8  | 51.5 | 40.4 | 60.8 | 47.8 |
| 14 | 37.1 | 31.2 | 44.2 | 32.9 |
| 28 | 23.8 | 26.2 | 27.2 | **20.0** |

Fixed and stratified are modestly best; pure-risk clustering is consistently worst (it
chases weather that doesn't predict the spikes).

**2. The honest headline: sparse field sampling of spiky N₂O is fundamentally uncertain.**
Even at **28 campaign days** the mean cumulative error is ~20–27%, and the **95th-percentile
(worst-case) error is 43–78%** depending on strategy. A realistic 6–10 visits/season carries
40–60% mean error and >100% worst-case. No sampling cleverness removes this — the variance is
intrinsic to episodic emissions you cannot time.

**3. Fixed-interval carries phase-aliasing risk.** Its error swings with the grid phase
(why the p95 column matters); a phase-randomised stratified grid is the more robust default.

## Why this result matters most
It quantifies **why portable continuous trace-gas analysers (LI-COR LI-7820) matter**: when
N₂O spikes are episodic and not predictable from weather, *any* field-campaign schedule leaves
20–80% cumulative uncertainty. The framework's value is therefore twofold and honest:
- where a driver *does* predict the spikes (Exp 1), risk-guided sampling helps;
- where it does *not* (Exp 3), the framework shows that no schedule suffices and continuous
  measurement is the answer — directly motivating the LI-COR investment.

## Limitations
- EC N₂O is noisy; daily means after p1–p99 clipping are the robust target, not half-hourly.
- "Truth" is the EC cumulative, itself uncertain; treat error magnitudes as relative.
- Single site/season (2012). The UKCEH semi-improved set is the next replication.
