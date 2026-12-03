# Freeze 2026-09-07

Aggregate cuts of the FAA National Wildlife Strike Database (NWSD), built from the
public FAA export of **2026-09-06**.

Corpus: **354,564 reports**, of which **22,210 (6.26 per cent)** are coded as damaging.
Complete incident years span 1990 to 2025; 2026 is partial and is excluded from every
year-over-year statement.

## Version history of this freeze

The aggregate tables of the 2026-09-07 freeze are byte-identical across all versions
listed here; later versions only add files.

| Version | Added |
|---|---|
| 2026-09-07 | the aggregate tables and the within-taxon cross-tabulations |
| 2026-09-07.2 | `wildlife_species_height_split_by_segment.csv`, `wildlife_outcome_variants.csv`, `wildlife_damage_level_coding.csv` |
| 2026-09-07.3 | `wildlife_operator_by_mass_class.csv` |
| 2026-09-07.4 | `wildlife_analysis_cube.csv`, `wildlife_duplicate_index_nr.csv`, `analysis-code-r7.zip`; this `FREEZE.md` rewritten to list every file and to correct two definitions (see below) |
| 2026-09-07.5 | `wildlife_speed_bins.csv`, `wildlife_night_by_airport.csv`, `wildlife_species_size.csv`; `wildlife_analysis_cube.csv` gains the `ac_mass`, `size` and `animals_struck` columns; `wildlife_outcome_cube.csv` added; code archive updated |
| 2026-09-07.7 | `wildlife_economics_totals.csv`, `wildlife_economics_aos_distribution.csv`, `wildlife_economics_by_year.csv` (cost, downtime and warning aggregates for the revised economics paper); code archive updated |
| 2026-09-07.8 | `wildlife_economics_disclosure.csv`, `wildlife_economics_damage_parts.csv`, `wildlife_economics_effects.csv`, `wildlife_economics_cost_cells.csv` (who states a cost, what was damaged, what the flight did, and the cells used to bound the unreported cost, for the expanded economics paper); code archive updated |

## What changed since version 2026-08-02

This freeze is built from a **later export of the source database** than version
2026-08-02, so counts differ and the two must not be mixed in one analysis. The FAA
record grows retroactively: reports arrive months after the strike, so earlier years keep
gaining rows.

| | 2026-08-02 | 2026-09-07 |
|---|---:|---:|
| Reports | 351,016 | 354,564 |
| Damaging | 22,122 | 22,210 |
| Busiest airport (KDEN) | 11,694 | 11,895 |

The airport-exposure cuts (`airport_exposure_rates_1990_2024.csv`,
`taf_airport_operations_1990_2024.csv`) belong to the earlier snapshot and are **not** in
this freeze. They remain at version DOI 10.5281/zenodo.22641177.

## Files

Aggregate tables:

- `wildlife_strikes_by_year_1990_2025.csv` — reports, damaging reports and fatalities by incident year
- `wildlife_strikes_by_airport.csv` — reports, damaging reports and fatalities per airport
- `wildlife_species_all.csv` — reports, damage rates and FAA size class per species
- `wildlife_family_damage_rates.csv` — damage rates per animal family and mass class
- `wildlife_aircraft_damage_rates.csv`, `wildlife_model_damage_rates_n2000.csv` — damage rates per aircraft type and model
- `wildlife_ga_species_damage_rates.csv` — damage rates per species, lighter mass class
- `wildlife_top_phases.csv` — reports by phase of flight
- `wildlife_segment_totals.csv`, `wildlife_segment_cuts.csv` — mass-class totals and marginal cuts by height band and light condition
- `FREEZE.json` — headline totals and definitions in machine-readable form

Analysis tables for *Composition or encounter? Decomposing the altitude and night-time
damage premiums in wildlife strikes to civil aircraft in the United States*:

- `wildlife_within_taxon_time_of_day.csv`, `wildlife_within_taxon_height.csv` — damage by animal family and light condition or height band, per mass class (preprint grouping)
- `wildlife_species_height_split.csv` — the height split inside named species, mass classes pooled (superseded by the next file)
- `wildlife_species_height_split_by_segment.csv` — the height split inside named species, per mass class
- `wildlife_outcome_variants.csv` — per-family counts under four codings of the outcome
- `wildlife_damage_level_coding.csv` — joint distribution of `DAMAGE_LEVEL` and `INDICATED_DAMAGE`
- `wildlife_operator_by_mass_class.csv` — `OPERATOR` mix of each mass class
- `wildlife_analysis_cube.csv` — report and damaging-report counts grouped by mass class, `AC_MASS`, stratum, preprint family grouping, FAA size code, height band, light condition, airspeed band, phase of flight, decade and number of animals struck; every analysis in revision 7 of the manuscript is a sum over its rows. `animals_struck` carries the FAA categories (1, 2-10, 11-100, more than 100), not a count
- `wildlife_duplicate_index_nr.csv` — the eight FAA report identifiers that occur twice in the export (one species code joined to two names)
- `wildlife_outcome_cube.csv` — the same counts by stratum under four codings of the outcome
- `wildlife_speed_bins.csv` — reports, damaging reports and the sum of recorded airspeeds by stratum, side of the 500 ft split, 40-kt band and 10-kt bin, so the airspeed grouping of the manuscript can be checked and repeated on narrower bins
- `wildlife_night_by_airport.csv` — the night contrast by airport, so its interval can be recomputed with a bootstrap over airports
- `wildlife_species_size.csv` — the FAA size code of each identified species
- `wildlife_economics_totals.csv` — reports, damaging reports, repair cost as entered and CPI-adjusted, other losses, downtime and warning-status counts, by mass class and for the window 1990-2025 as well as all years, with the reports that carry no mass class listed separately
- `wildlife_economics_aos_distribution.csv` — the distribution of stated downtime (median, mean, percentiles, tail shares), because its total is dominated by a few reports
- `wildlife_economics_by_year.csv` — reports, damaging reports, adjusted repair cost and downtime by incident year and mass class
- `wildlife_economics_disclosure.csv` — reports, reports stating a cost, reports stating a downtime, adjusted cost and downtime hours by mass class within four dimensions: damage grade, decade, whether the animal was identified, and whether an airport identifier is recorded. These are the fill rates behind the claim that disclosure is systematic rather than random
- `wildlife_economics_damage_parts.csv` — the same metrics plus median stated cost and median downtime for each damaged-part flag (`DAM_*`) and for "any engine". A report can name several parts, so the rows overlap and must not be summed
- `wildlife_economics_effects.csv` — the same metrics for each value of `EFFECT` (precautionary landing, aborted take-off, engine shutdown, other), for any effect recorded and for none. `EFFECT` is a comma-joined list, so these rows also overlap
- `wildlife_economics_cost_cells.csv` — for each mass class and damage grade: reports, reports stating a cost, the sum, and the 25th percentile, median, mean, 75th and 90th percentiles of the costs that are stated. These are the cells at which the paper values the damage-recorded reports that state no cost; the valuation is arithmetic under stated assumptions, not an imputation model, and nothing is written back into these files
- `wildlife_economics_disclosure_by_channel.csv` — damage grade by mass class within each value of `PERSON` (who filed the report) and of `SOURCE` (the channel by which it reached the database): reports, reports stating a cost, reports stating a downtime, adjusted cost and downtime hours (added in version .9)
- `wildlife_economics_disclosure_by_year_grade.csv` — the same metrics by incident year, mass class and damage grade, 1990-2025; Figure 1 of the economics paper is drawn from it (added in .9)
- `wildlife_economics_effect_coding.csv` — the same metrics with median stated cost and downtime for three codings of `EFFECT` (an effect recorded, the answer `None`, a blank field), by mass class and decade and over 1990-2025 (added in .9)
- `wildlife_economics_valuation_sensitivity.csv` — the value placed on damage-recorded reports that state no cost when the cells are cut finer than mass class × damage grade (by decade, effect coding, reporter, and decade × effect coding), at the 25th percentile, median and mean, with the number of silent reports that fall back to the coarse cell because a finer one holds fewer than five stated costs (added in .9)
- `wildlife_economics_disclosure_by_operator.csv` — the disclosure metrics by operator type (airline, business, private, government, unknown, from `OPID`; `UNKC`, an unknown commercial operator, counts as unknown), mass class and damage grade (added in .9)
- `wildlife_economics_disclosure_cube.csv` — damage-recorded reports and reports stating a cost by mass class, damage grade, reporter, channel group, decade, effect coding and operator type; the economics paper's logit of disclosure is fitted to these grouped counts, which gives exactly the report-level estimates (added in .9)
- `wildlife_economics_coding_by_channel.csv` — by `SOURCE` and period (1990-2014, 2015-2025): reports, damage-recorded reports, reports graded `M?` and reports with a blank `EFFECT` (added in .9)
- `wildlife_economics_cost_concentration.csv` — per mass class, the share of stated repair costs in the largest 1% of cost-bearing reports, the 100 largest and the single largest (added in .9)
- `wildlife_economics_update_lag.csv` — days from incident to the last update (`LUPDATE`) of damage-recorded reports of 2005-2024, with and without a stated cost, and for comparison of all damage-recorded reports of 1990-2004 (added in .9)
- `wildlife_economics_disclosure_cube_by_opid.csv` — the model cube split further by `OPID`, so the model's standard errors can be clustered by operator; reports under an unnamed-operator code are treated as independent downstream (added in .9)
- `wildlife_economics_stated_costs_by_cell.csv` — every stated repair cost on a damage-recorded report, keyed to its cube cell, so the stated costs can be sorted by the model's fitted propensity to disclose (added in .9)
- `wildlife_economics_aos_by_damage.csv` — reports stating a downtime and their hours, by whether they record damage, an effect on the flight but no damage, or neither (added in .9)
- `analysis-code-r9.zip` — the scripts and templates that write these files and build every number, table and figure of both manuscripts from this freeze, with their independent checkers; it replaces `analysis-code-r8.zip`, whose files it all carries

## Corrections in version .9

- `wildlife_economics_totals.csv`: `reports_with_aos_no_damage` and `aos_hours_no_damage` had dropped reports whose `DAMAGE_LEVEL` is blank, because `NOT (x IN (...))` is NULL when `x` is NULL. Blank counts as no damage (below), so for 1990-2025 and the two mass classes these are now 11,059 reports and 55,361 hours (previously 10,795 and 50,705). Every other row of the file is unchanged.
- `wildlife_economics_aos_distribution.csv`: two medians are written `2` and `4` instead of `2.0` and `4.0`. The values are the same; `AOS` is stored as an integer on some rows and a real on others, and among equal values the row the nearest rank landed on decided the type. The emitters now write an integral quantile as an integer.

## Definitions

- **Damage**: `DAMAGE_LEVEL` in (`M`, `M?`, `S`, `D`). `M?` records damage whose severity
  was not determined; it is not an uncertain event. A blank `DAMAGE_LEVEL` is counted as
  no damage; `INDICATED_DAMAGE` is 0 on 125,095 of the 125,096 blank reports
  (`wildlife_damage_level_coding.csv`).
- **Mass classes**: `AC_MASS` in (1, 2), aircraft up to 5,700 kg, and `AC_MASS` in (3, 4, 5),
  above 5,700 kg. In the CSV files and `FREEZE.json` these carry the historical labels
  `ga` and `commercial`; they are weight classes, not types of operation
  (`wildlife_operator_by_mass_class.csv`), and the manuscript calls them lighter and heavier.
- Reports without `AC_MASS` are a record-completeness artefact (damage is essentially
  never coded there) and are excluded from mass-class analyses.
- **Strata** in `wildlife_analysis_cube.csv`: eleven families from `SPECIES_ID` prefixes
  (deer `1G`, bats `1C`, other mammals `1`, waterfowl `J`, raptors `K`, owls `R`, gulls and
  terns `NE`, shorebirds `N`, pigeons and doves `O`, songbirds `Y`/`Z`, herons and egrets
  `I`), `Other identified` for identified species outside those prefixes, and unidentified
  birds by the size in their code (`UNKBS`, `UNKBM`, `UNKBL`; `UNKB` and `UNKBB` as size not
  recorded). Column `family_v1` keeps the preprint grouping, in which the last two groups
  were one `Unidentified / other` stratum.

## Caveat

The NWSD is a voluntary reporting system. Reporting has widened over the period and is
not neutral with respect to outcome: damaging strikes are reported more completely than
minor ones. Every count here is a lower bound, and growth in yearly report counts should
not be read as growth in strikes.

Licence: CC BY 4.0. Attribution: Kolomiiets, Denys (ORCID 0000-0003-3212-3251).
