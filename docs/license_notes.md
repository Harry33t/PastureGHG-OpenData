# License Notes

Verified 2026-06-02. Read before re-hosting any data or publishing the repo.

| Dataset | License | What you may do | Watch out |
|---------|---------|-----------------|-----------|
| Harris / Kaserstatt | CC BY 4.0 | Redistribute with attribution | Cite Harris et al. 2018, doi:10.1016/j.scitotenv.2018.02.119 |
| UKCEH sheep urine (both) | Open Government Licence | Redistribute with attribution | Attribute UKCEH/EIDC + dataset DOI |
| Easter Bush EC N₂O | Open Government Licence | Redistribute with attribution | — |
| NWFP | CC BY 4.0 | Redistribute with attribution | Registration required; cite Orr et al. 2016 + BBSRC grant |
| Germany mowing events | CC BY 4.0 | Redistribute with attribution | — |
| **EuroCrops** | **CC BY-SA 4.0** | Redistribute **only under the same ShareAlike license** | ShareAlike is viral — derivative parcel data inherits CC BY-SA |
| NPKGRIDS | CC BY 4.0 | Redistribute with attribution | — |
| SoilGrids 2.0 | CC BY 4.0 | Redistribute with attribution | Older 2017 product was ODbL — use v2.0 |
| **NZ bovine urine** | **CC BY-NC-ND 4.0** | **Do NOT re-host raw or derived data** | Non-commercial + No-derivatives. Repo keeps a download script + citation only; show aggregate results only |
| LHGI China grazing | Ambiguous (data CC BY 4.0 / article CC BY-NC-ND) | Confirm with authors before reuse | — |
| GRACEnet | CC0 | Anything | — |
| Fort Collins | US Public Domain | Anything | — |

## Repo rule of thumb
- **Re-hostable in `data_raw/`:** Harris, UKCEH, Easter Bush, Germany mowing, NPKGRIDS, SoilGrids, NWFP (CC0 / CC BY / OGL).
- **Script + citation only, never commit data:** NZ bovine urine (NC-ND). Use folder name `nz_bovine_urine_DO_NOT_REHOST/` kept out of git.
- **EuroCrops:** if you commit derived parcels, the repo's data license for that derivative must be CC BY-SA 4.0.
