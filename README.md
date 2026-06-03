# PastureGHG-OpenData

**Spatial, data-driven sampling for soil greenhouse-gas risk in grazed pasture systems** — an
open-data framework. On real open datasets it studies *when* and *where* to measure soil
nitrous oxide (N₂O), showing that choosing sampling times/locations from weather and
management drivers captures episodic "hot moments" far more efficiently than blind random or
fixed-interval sampling.

> This is **sampling prioritisation / risk stratification**, *not* calibrated emission
> prediction. The framing is deliberately conservative.

## Experiments and findings

| # | Question | Data | Key result |
|---|----------|------|------------|
| 1 | Mean estimation, short spikes | Harris/Kaserstatt automatic-chamber N₂O (~2-hourly) | Risk-guided sampling on empirically-identified drivers (rainfall + soil temperature) ~doubles hot-point capture; an inverse-probability (Hájek) correction removes the averaging bias → best-or-tied accuracy at every budget. |
| 2 | Cumulative, sustained pulse | UKCEH real sheep urine-patch N₂O (8/day) | For a sustained pulse, naive "hot-spot chasing" is the *worst* for the seasonal total; even / stratified (grid + risk) sampling wins. |
| 3 | Season-cumulative, continuous | Easter Bush eddy-covariance N₂O (half-hourly, ~6 mo) | When spikes are episodic and weather-unpredictable (r≈0), no schedule helps — even 28 campaign-days leave ~20–27% mean (43–78% worst-case) cumulative error. |
| 4 | Where to measure | EuroCrops paddocks + SoilGrids + NASA POWER | A transparent paddock-scale N₂O risk map over 5,432 real grassland fields, with a prioritised sampling plan. |

**Synthesis (decision rule):** the best sampling design is regime-dependent — risk-guided for
short spikes with a known driver, a stratified grid as the robust default; naive hot-spot
chasing degrades cumulative estimates, and weather-unpredictable spikes leave irreducible
uncertainty that motivates continuous measurement. Full write-up: `docs/working_paper.md`
(typeset PDF: `outputs/pdf/working_paper.pdf`).

## Repository layout
```
experiments/   01–04  reproducible analyses (one per experiment above)
scripts/       spatial risk map + 3D terrain visualisation (fetch_dem, build_3d_demo, …)
docs/          data inventory, licences, per-experiment results, working paper (md + tex)
outputs/       figures, result tables (csv/parquet), the working-paper PDF
```
Raw datasets are not committed (large; some licences restrict re-hosting) — fetch them with
the scripts and the notes in `docs/data_inventory.md` and `docs/download_next_data.md`.

## Reproduce
```
pip install pandas numpy scikit-learn matplotlib geopandas rasterio pyarrow requests
python3 experiments/01_sampling_strategy.py
python3 experiments/02_urine_cumulative.py
python3 experiments/03_easter_bush_season.py
python3 experiments/04_spatial_risk_map.py     # fetches SoilGrids WCS + NASA POWER (online)
```

## Data & licences
See `docs/data_inventory.md` (verified sizes / frequencies / licences) and
`docs/license_notes.md`. N₂O flux data: Harris/Kaserstatt (CC BY 4.0), UKCEH urine patches and
Easter Bush (Open Government Licence). Spatial layers: EuroCrops (CC BY-SA 4.0), SoilGrids
(CC BY 4.0), NASA POWER. NZ bovine-urine data is CC BY-NC-ND and is cited only, never re-hosted.
