# When and where to measure soil N₂O: an open-data framework for sampling design in grazed pasture systems

*Working paper / proof-of-concept — draft for discussion. Not peer-reviewed.*

**Author:** Guanxiong Huang (College of Information Engineering, Northwest A&F University, Yangling, China · harry.huang@nwafu.edu.cn), 2026
**Code & data:** https://github.com/Harry33t/PastureGHG-OpenData (this repository)

---

## Abstract

Nitrous oxide (N₂O) emissions from grazed pasture are dominated by short-lived "hot
moments" triggered by urine deposition, fertiliser and rainfall rewetting. Because these
events are episodic, infrequent field sampling can mis-estimate cumulative emissions, yet
high-frequency measurement is costly. We ask a practical question — *given a fixed number of
field campaigns, how should you choose when to sample?* — and answer it empirically using
three open, real N₂O datasets spanning three emission regimes: automatic-chamber fluxes from
an alpine meadow (short spikes), automatic-chamber fluxes from a sheep urine-patch experiment
(a sustained pulse), and six months of continuous eddy-covariance flux from an intensively
grazed grassland (episodic spikes). We compare random, fixed-interval, risk-guided and
stratified sampling, with risk scores built only from weather covariates known at decision
time. We find no universal winner: where a weather driver predicts the spikes, risk-guided
sampling with an inverse-probability correction roughly doubles hot-moment capture without
biasing the estimate; where it does not, even or stratified coverage is best and naive
"hot-spot chasing" is actively harmful to cumulative estimates; and where spikes are episodic
and weather-unpredictable, no schedule removes a 20–80% cumulative uncertainty. We distil
these into a simple decision rule for sampling design, and argue the result quantifies the
value of continuous trace-gas analysers (e.g. LI-COR) for pasture N₂O. The framework uses
only open data and is designed to transfer to New Zealand pasture systems and LI-COR field
campaigns.

---

## 1. Introduction

Agriculture is the dominant source of New Zealand's greenhouse-gas emissions (≈53% of gross
emissions; N₂O ≈9%, almost all agricultural). Soil N₂O from grazed pasture is notoriously
variable in space and time: a large fraction of annual emission occurs in brief "hot moments"
following urine/dung deposition, nitrogen fertilisation, and rainfall-driven rewetting of dry
soil. This episodic behaviour makes emissions hard to measure: low-frequency manual chamber
campaigns can miss the peaks and produce unreliable cumulative estimates, while continuous or
high-frequency measurement is expensive and labour-intensive.

Portable trace-gas analysers (e.g. LI-COR LI-7820 for N₂O, LI-7810 for CH₄) now let
researchers take many more samples per day at lower cost — but field effort is still finite,
so *where and when to deploy them* remains a real decision. This paper treats sampling design
itself as the object of study. Rather than predicting absolute emissions (which requires
site-calibrated flux data we do not assume), we ask whether weather- and management-informed
**risk-guided sampling** can recover cumulative emissions and detect hot moments more
efficiently than blind sampling, and under what conditions.

We deliberately frame this as **sampling prioritisation / risk stratification, not calibrated
emission prediction**. The contribution is (i) an organised, reproducible pipeline over open
pasture-N₂O data, (ii) a controlled comparison of sampling strategies on real flux series, and
(iii) a transferable decision rule — including an honest delineation of when clever sampling
helps and when it cannot.

## 2. Data

All datasets are open. We use three flux datasets spanning distinct emission regimes, plus
co-located weather data as risk covariates.

| Dataset | System | N₂O method / frequency | Licence | Role |
|---|---|---|---|---|
| Harris/Kaserstatt (PANGAEA) | alpine meadow, control vs fertilised | automatic chamber, ~2-hourly | CC BY 4.0 | short spikes |
| UKCEH sheep urine-patch (organic soil) | real/artificial sheep urine, grazed upland | automatic chamber, 8×/day | OGL | sustained pulse |
| Easter Bush (CEH/EIDC) | intensively grazed grassland | eddy covariance, half-hourly, ~6 mo continuous | OGL | episodic spikes |

Risk covariates (rainfall, soil/air temperature, and where available soil moisture / mineral
N) come bundled with each flux dataset. The wider inventory of transferable open data
(EuroCrops parcels, Sentinel-2, grassland mowing events, SoilGrids, NASA POWER, NPKGRIDS) is
documented in `docs/data_inventory.md` for the spatial extension (Section 6).

## 3. Methods

**Ground truth.** For each dataset we treat the high-frequency flux as the reference series
and compute the period-cumulative (or campaign-mean) emission from it. EC N₂O is cleaned
(remove the −9999 sentinel; clip half-hourly values to the 1st–99th percentile to tame
instrument noise) and aggregated to robust daily means.

**Sampling strategies.** Given a budget of *K* samples we compare: **random**; **fixed-
interval** (even spacing, averaged over all phase offsets); **risk-guided** (sample
probability ∝ a weather-risk score); and **stratified** (an even baseline grid plus extra
samples allocated to high-risk windows). The risk score is a z-scored sum of weather/soil
covariates **known at decision time only** — never the flux value — so the comparison is not
circular.

**Estimators.** For the cumulative target we use standard chamber practice: linear-interpolate
flux between sampled days and integrate. Because preferential (risk-weighted) sampling biases
a naive average upward, for the mean target we also apply an **inverse-probability (Hájek)
estimator** that re-weights samples by 1/(selection probability).

**Metrics.** Absolute error in the cumulative/mean flux; probability of including a
hot-moment point (top-20% flux); and the 95th-percentile error (worst-case / aliasing risk).

## 4. Results

### 4.1 Short spikes with a known driver — risk-guided + IPW wins (Harris)
At the alpine site the textbook a-priori risk guess (soil moisture + rewetting) had **no**
correlation with N₂O (r = −0.03) and did not help — the framework correctly manufactured no
false signal. Letting the data choose the driver, **rainfall pulses + soil temperature**
tracked the flux (r = +0.25). Risk-guided sampling on these drivers **roughly doubled
hot-point capture** at every budget (e.g. 3.1× at 3 samples, 1.6× at 10). Naive averaging of
the preferentially-sampled data was biased high, but the **inverse-probability correction**
removed the bias, giving the **best-or-tied cumulative accuracy at every budget** — better
detection *and* unbiased estimation. (Fig. `sampling_strategy_comparison.png`.)

### 4.2 A sustained pulse — even/stratified wins, hot-spot chasing backfires (UKCEH urine)
Real sheep-urine patches produced a delayed, sustained ~2-week N₂O pulse in mid-September,
≈7 weeks after application. For the **cumulative** target, **pure risk-clustering was the
worst** strategy (it sacrifices coverage of the rest of the curve), while **fixed-interval and
stratified** sampling were best (stratified 15.9% vs random 20.4% vs pure-risk 34.9% at 14
visits). Even coverage is hard to beat when the hot moment is broad. (Fig.
`urine_cumulative_comparison.png`.)

### 4.3 Episodic, weather-unpredictable spikes — no schedule suffices (Easter Bush)
On the continuous EC season the spikes were management-driven and **not** predictable from
weather (r = 0.04). No timing strategy beat even coverage; pure-risk clustering was again
worst. The honest headline: even at **28 campaign days** the mean season-cumulative error was
~20–27% and the **worst-case (95th-percentile) error 43–78%**; a realistic 6–10 visits carried
40–60% mean and >100% worst-case error. The uncertainty is intrinsic to episodic emissions one
cannot time. (Fig. `easter_bush_season_comparison.png`.)

## 5. A decision rule for N₂O sampling design

| Emission regime | Is the hot moment predictable from weather? | Best strategy | Note |
|---|---|---|---|
| Short spike (Exp 1) | yes (driver identified) | **risk-guided + IPW** | doubles capture; IPW removes averaging bias |
| Sustained pulse (Exp 2) | weakly | **fixed / stratified** | even coverage wins; hot-spot chasing backfires |
| Episodic spike (Exp 3) | no (r≈0) | **stratified grid** | no schedule removes 20–80% cumulative uncertainty |
| Unknown / mixed | — | **stratified (grid + risk)** | robust: never worse than random, captures pulses, protects the cumulative |

Two messages cut across all three: (1) naive "just sample the hot spots" degrades cumulative
estimates and should be avoided unless detection is the only goal; (2) where weather cannot
predict the spikes, **continuous/automated measurement is the only way to constrain cumulative
N₂O** — a direct, quantified argument for portable trace-gas analysers.

## 6. From *when* to *where*: a paddock-scale risk map

Experiments 1–3 answer *when* to sample; deployment also needs *where*. Using only open data
we build a paddock-scale N₂O risk map over **5,432 real permanent-grassland fields** (EuroCrops,
Eifel, NRW; median 0.81 ha). Each paddock is scored by a transparent agronomic rule —
poorly-drained high-clay soils denitrify, high soil N adds substrate, a wet/rewetting season
scales risk — from SoilGrids (clay, nitrogen) and NASA POWER climate:
`risk = (0.55·z(clay) + 0.45·z(nitrogen))·season_modifier`. The output is a risk choropleth, a
high/medium/low priority-tier map, and a ready LI-COR sampling plan of the top-20 paddocks with
coordinates and the reason each was prioritised (Fig. `parcel_risk_map.png`). This is
stratification, not prediction; the pattern is soil-resolution-limited (SoilGrids 250 m) and is
designed to take further open layers (mowing-event intensity, DEM topographic wetness, Sentinel-2
vegetation). It transfers to NZ by swapping EuroCrops → Massey/Whenua Haumanu paddocks and
SoilGrids → S-map.

## 7. Transfer to New Zealand pasture systems

The pipeline is built around a generic (timestamp, flux, weather-covariate) table plus a
spatial layer stack, so it transfers directly to: (a) Massey / Whenua Haumanu LI-COR campaigns —
the decision rule tells field teams when risk-guidance is worth it and when to default to a
stratified grid (the *when*); and (b) a NZ paddock risk map (the *where*) by swapping in S-map
soils and NZ paddock boundaries. Because farm-level grazing, fertiliser and LI-COR data are
rarely open, this first version uses open international datasets and is explicitly designed to be
calibrated with Massey field data when available.

## 8. Limitations
- Sampling prioritisation, not calibrated emission prediction. Absolute error magnitudes are
  relative to each dataset's own reference, which is itself uncertain (EC noise; chamber
  replicate means).
- Three sites, three seasons; not yet a multi-site meta-analysis. The UKCEH semi-improved set
  and additional EC sites are the natural replications.
- Daily aggregation; sub-daily diel structure is not exploited.

## 9. Conclusion
Treating sampling design as the object of study, on real open N₂O data, yields a practical and
honest result: risk-guided sampling helps only when a driver genuinely predicts the hot
moments, naive hot-spot chasing harms cumulative estimates, a stratified grid-plus-risk design
is the robust default, and episodic weather-unpredictable N₂O leaves large irreducible
sampling uncertainty that motivates continuous measurement. The framework is reproducible from
open data and ready to transfer to New Zealand pasture GHG campaigns.

---

### Data availability
All datasets are open (CC BY 4.0 / Open Government Licence); see `docs/data_inventory.md` and
`docs/license_notes.md`. NZ bovine-urine data (CC BY-NC-ND) is cited only, not re-hosted.
Code: `experiments/01–03`, reproducible with `pandas numpy scikit-learn matplotlib`.

### Key references (to be completed)
- Harris et al. 2018, *Sci. Total Environ.* (Kaserstatt fluxes; doi:10.1016/j.scitotenv.2018.02.119)
- UKCEH/EIDC sheep urine-patch GHG datasets (Uplands-N2O; OGL)
- Easter Bush EC N₂O, CEH/EIDC (doi:10.5285/7f54018c-3071-4213-8cee-78f8bd57977d)
- NZ Greenhouse Gas Inventory 1990–2024 (agricultural N₂O/CH₄ shares)
