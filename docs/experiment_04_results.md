# Experiment 4 — Paddock-scale N₂O risk map: WHERE to deploy LI-COR

**The spatial complement to Experiments 1–3 (when → where).** Risk stratification over
real grassland paddocks from open data only.
**Script:** `experiments/04_spatial_risk_map.py`
**Outputs:** `outputs/parcel_risk_map.png`, `sampling_plan_parcels.csv`, `parcel_risk_scores.parquet`

## Data (all open)
- **EuroCrops NRW** — real permanent-grassland field boundaries (CC BY-SA 4.0). AOI = a
  compact rural area of the Eifel, southern NRW: **5,432 grassland paddocks**, median 0.81 ha.
- **SoilGrids 250m** (CC BY 4.0, via WCS AOI subset): clay (g/kg) as a drainage/denitrification
  proxy, nitrogen (cg/kg) as substrate. Sampled at every paddock centroid (0 gaps).
- **NASA POWER** daily climate (free): Apr–Sep 2021 rainfall/temperature → a season-level
  rewetting/wetness context for the whole AOI.

## Method (transparent rule — same logic as Exp 1–3)
Agronomic reasoning: poorly drained (high-clay) soils go anaerobic and denitrify; more soil N
= more substrate; a wet/rewetting season scales the whole AOI's risk. So per paddock:

```
risk = (0.55·z(clay) + 0.45·z(nitrogen)) · season_modifier
```

Paddocks are split into high/medium/low terciles; the top-20 become a LI-COR sampling plan
(`sampling_plan_parcels.csv`) with lon/lat and a plain-language reason per site.

## Output
- A paddock-level **N₂O risk choropleth** with the top-20 LI-COR sites marked, plus a
  high/medium/low **priority-tier map** (1,813 / 1,810 / 1,809 paddocks).
- Median clay 254 g/kg (~25%), median soil N 659 cg/kg; Apr–Sep 2021 = 541 mm, 48% wet days.
- A ready-to-use **sampling plan** table: the 20 highest-risk paddocks with coordinates and
  the soil reason they were prioritised.

## Honesty / limitations
- **Risk stratification, not emission prediction** — no calibrated flux; the score ranks
  *where to measure first*, exactly as Experiments 1–3 rank *when*.
- **Soil-resolution dominated:** SoilGrids is 250 m, coarser than the paddocks, so adjacent
  paddocks sharing a soil pixel get similar scores. The spatial pattern is therefore mostly
  soil-driven; finer differentiation needs the next layers.
- **Climate is an AOI-level scalar** (POWER ~0.5°), not a within-AOI differentiator here;
  2021 had no qualifying dry-spell→rewetting pulse in this AOI.
- **Next layers (designed in, not yet added):** real management events (Germany grassland
  mowing-events COG → fertiliser/cut intensity), a DEM topographic-wetness index (low-lying
  wet zones), and Sentinel-2 NDVI/NDWI (vegetation vigour / regrowth) via Earth Engine.

## Transfer to New Zealand
Swap EuroCrops for Massey/Whenua Haumanu paddock boundaries (or LIC/regional-council parcels);
SoilGrids → S-map; NASA POWER stays. The same script then produces a NZ paddock LI-COR
sampling plan. This is the "where" half of the LI-COR deployment decision; Experiments 1–3 are
the "when" half.
