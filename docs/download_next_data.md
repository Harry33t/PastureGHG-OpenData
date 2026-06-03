# How to get the stronger ground-truth datasets

Experiment 1 runs on the already-downloaded Harris data. To show the risk-guided
benefit on data with **strong management/moisture-driven N₂O hot moments**, add one or
both of these. Both are open but need a (free) EIDC account — direct/scripted download is
blocked by a login + order step, so download manually once, then drop the CSVs in place.

## 1. Easter Bush EC N₂O (BEST — continuous half-hourly, intensively grazed)
- Landing: https://catalogue.ceh.ac.uk/documents/7f54018c-3071-4213-8cee-78f8bd57977d
- DOI: 10.5285/7f54018c-3071-4213-8cee-78f8bd57977d · Licence: Open Government Licence
- Steps: open the landing page → "Order/Download" → sign in / register (free) → accept OGL
  → download the ZIP → unzip CSVs into `data_raw/easter_bush/`.
- Why: half-hourly eddy-covariance N₂O over ~6 continuous months on grazed grassland →
  enables the **season-cumulative** version of Experiment 1 (no campaign gaps) and a far
  stronger hot-moment signal. **Check the N₂O column's gap fraction first.**

## 2. UKCEH sheep urine-patch GHG (real urine → real N₂O hot moments)
- Organic soils: https://catalogue.ceh.ac.uk/documents/01811fce-1e0f-43be-8649-336b5c51d6cf
- Semi-improved: https://catalogue.ceh.ac.uk/documents/0434c74c-4a8e-45b8-a187-13e422c0ed0f
- Licence: Open Government Licence · automated chambers 8×/day + soil moisture/chemistry/met.
- Steps: same EIDC order/login flow → unzip into `data_raw/ukceh_organic_urine/` and
  `data_raw/ukceh_semi_improved_urine/`.
- Why: real urine-patch N₂O pulses with co-measured soil moisture and mineral N — the
  classic "hot moment" case; lets the risk model use soil mineral-N + WFPS as drivers.

## Then
`experiments/01_sampling_strategy.py` is written around a (datetime, flux, covariates)
table — point its loader at the new CSVs to rerun the identical comparison. Expect the
risk-guided advantage to be larger than at Kaserstatt.

## Optional CH₄/CO₂ extension — North Wyke Farm Platform
30-min eddy-covariance CO₂/CH₄ for three grazed farmlets (N₂O not yet released).
Register free at https://nwfp.rothamsted.ac.uk/ . Use the 2017→mid-2019 all-grazed window.
CH₄ is the larger NZ agricultural GHG source, so a CH₄ version strengthens the NZ framing.
