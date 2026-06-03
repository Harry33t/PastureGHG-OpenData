# Experiment 2 — How many field visits to estimate cumulative urine-patch N₂O?

**Data:** UKCEH organic-soil **sheep urine-patch** N₂O (Open Government Licence),
automated chambers ~3-hourly (8×/day), real-urine treatment (4 chambers), applied
24/07/2017 at 920–930 kg N ha⁻¹.
**Covariates:** on-site hourly rainfall, soil/air temperature, WFPS, soil-solution mineral N.
**Script:** `experiments/02_urine_cumulative.py` · **Outputs:** `outputs/urine_cumulative_comparison.png`, `urine_cumulative_results.csv`

## Setup
The real-urine N₂O hot moment is a **delayed, sustained ~2-week pulse in mid-September**
(~7 weeks after application; 17 of 81 days exceed the 80th-percentile flux). We treat the
high-frequency daily mean as ground truth (cumulative ≈ 432 µg N₂O-N m⁻² h⁻¹·day) and ask:
with only *K* field-campaign days, how accurately do you estimate the **cumulative**
emission (linear-interpolate between visits, integrate — standard chamber practice), and do
you **catch the pulse**? Four strategies: random, fixed-interval, pure risk-clustering, and
**stratified** (even baseline grid + extra samples in high-risk weather windows). Risk uses
only antecedent rainfall + soil temperature.

## Findings — the nuance is the point

**1. Pure "chase the hot spots" sampling is the WORST for cumulative estimates.**
Clustering samples on high-risk days sacrifices coverage of the rest of the curve, so the
cumulative error is *highest* (e.g. 46% vs 14–36% at 8 visits). A naive "just sample after
rain" rule backfires if your target is the seasonal total.

**2. For a SUSTAINED pulse, even coverage is hard to beat.**
Fixed-interval sampling catches the 2-week pulse essentially every time and gives the lowest
cumulative error at high effort (5.4% at 20 visits). When the hot moment is broad, you don't
need to be clever about *when* — you need to be evenly spread.

**3. Stratified (grid + risk extras) is the robust default.**
It beats random at every budget, is competitive with fixed on cumulative accuracy
(15.9% vs 25.4% at 14 visits; 8.7% vs 5.4% at 20), and **guarantees hot-moment capture by
~10 visits**. It never collapses the way pure risk-clustering does.

| cumulative error (%) | random | fixed | risk (pure) | stratified |
|---|---|---|---|---|
| 8 visits  | 35.9 | **14.4** | 46.1 | 28.4 |
| 14 visits | 20.4 | 25.4 | 34.9 | **15.9** |
| 20 visits | 15.1 | **5.4** | 25.6 | 8.7 |

**4. Weak weather coupling here (r = 0.13).** The September pulse is decoupled from simple
antecedent rainfall at daily scale — so risk-guidance has little signal to exploit, and the
experiment honestly reflects that (risk doesn't help; stratification protects against it
hurting).

## Synthesis with Experiment 1 — the decision rule
| regime | best strategy | why |
|---|---|---|
| short spike, strong known driver (Exp 1, Harris) | **risk-guided + IPW** | doubles peak capture; IPW removes the averaging bias |
| sustained pulse, target = cumulative (Exp 2, urine) | **fixed or stratified** | even coverage wins; pure risk-clustering backfires |
| unknown / mixed | **stratified (grid + risk)** | robust: never worse than random, captures pulses, protects the cumulative |

**Practical message:** the framework doesn't claim "AI picks better points" universally —
it identifies *which sampling design fits the emission regime*, and warns that naive
hot-spot chasing degrades cumulative budgets. That is genuine measurement-campaign decision
support, validated on real urine-patch data.

## Limitations
- Daily aggregation of a 3-hourly series; cumulative defined over the 81-day high-frequency
  window (the monthly tail is excluded).
- Single site/soil (organic histosol, Snowdonia). The semi-improved-grassland UKCEH set and
  Easter Bush EC series (both downloaded) are the natural next replications.
- "Truth" is the chamber mean of 4 replicates, not an independent reference.
