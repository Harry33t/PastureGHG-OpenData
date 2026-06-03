# Data Inventory — PastureGHG-OpenData

> Verified open-data inventory for the project *"GeoAI-Guided Sampling for Soil
> Greenhouse-Gas Risk in Grazed Pasture Systems"*.
> Every size / license / frequency below was **checked against the source page or API**
> on 2026-06-02. Where a fact could not be confirmed it is flagged "UNVERIFIED".

## The decisive question — answered

The core experiment (risk-guided sampling vs random/fixed sampling) only works if the
ground-truth N₂O flux series is **high-frequency enough to resolve episodic hot moments**
(which last days). Weekly manual chamber data is *not* good enough — it has already
missed the hot moments before you start.

**Result of verification:** the experiment is viable, but **not** with the datasets the
original GPT plan emphasised. The usable high-frequency series are listed in Tier 1.

---

## Tier 1 — High-frequency N₂O flux (ground truth for the sampling experiment)

| # | Dataset | Frequency / system | Open? | Size | Use |
|---|---------|--------------------|-------|------|-----|
| 1 | **Harris / Kaserstatt Alm** (PANGAEA) | **Automatic chamber, ~2-hourly**, ~3.5 mo (Aug–Nov 2011), alpine meadow, control vs fertilised | CC BY 4.0 | ~7 MB | **PRIMARY MVP.** Already downloaded → `data_raw/harris_kaserstatt/` |
| 2 | **UKCEH organic-soil sheep urine** (EIDC) | **Automated chamber 8×/day** + monthly manual, 2017-07→2018-03 | Open Government Licence | CSV, size not published | Cross-site validation; N₂O/CO₂/CH₄ + soil moisture/chem/met |
| 3 | **UKCEH semi-improved upland sheep urine** (EIDC) | **Automated chamber 8×/day** + monthly manual, 2016-03→2017-10 | Open Government Licence | CSV, size not published | Second independent urine-patch case |
| 4 | **Easter Bush, Scotland** (CEH/EIDC) | **Eddy covariance, half-hourly** N₂O (QCL), ~6 mo (2012), intensively grazed grassland | Open Government Licence | CSV | Strong EC ground truth — **check N₂O gap fraction first** |

DOIs / URLs:
- Harris: https://doi.org/10.1594/PANGAEA.907623 · data zip `https://store.pangaea.de/Publications/HarrisE-etal_2018/FluxData.zip`
- UKCEH organic: https://doi.org/10.5285/01811fce-1e0f-43be-8649-336b5c51d6cf
- UKCEH semi-improved: https://doi.org/10.5285/0434c74c-4a8e-45b8-a187-13e422c0ed0f
- Easter Bush: https://doi.org/10.5285/7f54018c-3071-4213-8cee-78f8bd57977d

### Closed but ideal (note for the PhD framing, do not wait on these)
- **NZ Troughton Farm** (Liang et al.) — half-hourly EC N₂O, **4 years**, grazed dairy + fertiliser. No open repository; would need author contact.
- **North Wyke N₂O** — single analyser installed 2023, "to be added to the portal in due course." Not released yet.

---

## Tier 1b — North Wyke Farm Platform (real farm, but CH₄/CO₂ not N₂O)

NWFP has genuinely open **30-min eddy-covariance CO₂ (since 2017) and CH₄ (since 2018)**
for three grazed farmlets, plus full management events, 15-min hydrology/water-quality,
soil moisture, and meteorology. **N₂O is NOT yet released.**

- Use it if the demo extends to **CH₄/CO₂** (CH₄ is the bigger NZ agricultural source, ~48%).
- Registration required (free), CC BY 4.0.
- EC GHG dataset: https://doi.org/10.23637/rothamsted.98y52 · Portal: https://nwfp.rothamsted.ac.uk/
- Cleanest all-grazed window: **2017-01 → mid-2019** (before Red farmlet → arable).

---

## Tier 2 — Spatial / management / climate / soil (for the parcel risk-map demo)

| Dataset | Use | Size | License | Access |
|---------|-----|------|---------|--------|
| **Germany grassland mowing events** (Zenodo 10609590) | Real management events (mowing freq + DOY), 2017–2021 | 9.4 GB total (~1.9 GB/yr) | CC BY 4.0 | **COG — range-read one ROI, don't full-download** |
| **EuroCrops** | Real EU parcel boundaries + crop/pasture labels | NRW geoparquet 134 MB / shapefile zip 277 MB | **CC BY-SA 4.0 (ShareAlike!)** | Per-region file (Zenodo / Source Cooperative) |
| **NPKGRIDS** | N fertiliser-input proxy, 173 crops, 0.05° | 516 MB | CC BY 4.0 | GEE asset `projects/sat-io/open-datasets/NPKGRIDS` (no download) |
| **SoilGrids 250m** (ISRIC) | pH, SOC, bulk density, texture, N — 6 depths | small per-AOI | CC BY 4.0 | WCS AOI subset / GEE `ISRIC/SoilGrids250m/v2_0` |
| **Sentinel-2 SR** | NDVI/NDWI/NDRE/EVI, vegetation/moisture | export AOI stats only | free | Google Earth Engine |
| **NASA POWER Daily** | rainfall, temp, dry-spell, rewetting | KB–MB/point | free, no auth | API `https://power.larc.nasa.gov/api/temporal/daily/point` |
| **ERA5-Land** | gridded climate / soil-moisture proxy (fallback) | per-AOI MB–GB | free (CDS) | only if NASA POWER insufficient |

---

## Do NOT download / do NOT rely on

| Dataset | Reason |
|---------|--------|
| **NZ bovine urine** (Figshare 1021503) | The Figshare record holds **only journal supplementary files** (an .ai figure + a .docx) — **no raw flux data**. Underlying paper is sparse manual chambers (~15 N₂O points/72 days). License CC BY-NC-ND. Cite in text only. |
| **German plant-diversity grazing N₂O** (Figshare 13721041) | Weekly manual chambers, "daily" values are interpolated. Real `datasheet.xlsx` (0.46 MB, CC BY 4.0) usable as a data table but **not** a hot-moment ground truth. |
| **GRACEnet / Fort Collins** | Campaign-based weekly/biweekly manual chambers — too sparse for resampling. (CC0 / US Public Domain; fine as background tables only.) |
| **LHGI China grazing intensity** | 17 GB (larger than originally cited), data/article license conflict, region is western China — not the demo AOI. Optional only. |
| **Full Sentinel-2 imagery / full SoilGrids / full mowing 9.4 GB / Fields of The World full** | Unnecessary; use AOI/COG/GEE partial access. |

---

## Recommended minimal download package

**Batch 1 — run the sampling experiment today (<10 MB):**
1. Harris/Kaserstatt (✅ already in `data_raw/harris_kaserstatt/`)
2. Easter Bush EC N₂O (EIDC, OGL)
3. UKCEH two sheep-urine sets (EIDC registration)

**Batch 2 — parcel risk-map demo (5–10 GB):**
EuroCrops NRW (134 MB) · Germany mowing one-year ROI (COG) · Sentinel-2 via GEE ·
NASA POWER · SoilGrids AOI · NPKGRIDS via GEE.

Local disk: 20 GB does the first version comfortably.
