# WPdx+ data notes (verified 2026-12-02)

Findings from profiling the full download. Every number here comes from the actual file.

## Shape
- 440,270 rows × 73 columns. One row = the **latest survey** of one water point.
- 19 countries: Nigeria 99,245 · Uganda 98,767 · Sierra Leone 29,614 · Liberia 28,452 · Ghana 26,367 · Ethiopia 24,488 · Kenya 21,953 · Bangladesh 20,084 · Zimbabwe 17,573 · Tanzania 17,518 · India 13,843 · Eswatini 12,546 · Zambia 6,643 · Haiti 6,276 · Rwanda 6,114 · South Sudan 6,099 · CAR 2,362 · Malawi 1,884 · Guatemala 442.
- `report_date`: mostly 2010–2021 (2015 = 101k, 2010 = 72k). Only ~27k from 2022–2025. There are outliers in 1900, 1905 and the 1970s.

## Target: use `status_id`, NOT `status_clean`
`status_id` = "was any water available on the day of the visit" (Yes / No / Unknown).

`status_clean` is unreliable:

| status_clean ↓ / status_id → | No | Unknown | Yes |
|---|---|---|---|
| Non-Functional | 79,822 | 27,344 | **123,682** |
| Functional | 916 | 1 | 37,723 |
| Functional, needs repair | 1,140 | 3 | 70,849 |
| Functional, not in use | 84 | 0 | 81,853 |
| Non-Functional, dry season | 8,063 | 37 | 2,533 |
| Abandoned/Decommissioned | 1,411 | 1,533 | 101 |
| Others | 1,095 | 0 | 2,080 |

92,563 rows with an empty raw `status` were mapped to "Non-Functional", and so were ~8,400 whose raw status says "Fully Functional".
After dropping Unknown: **411,352 labelled rows, 22.5% No (not working).**

"Not working" rate by country (% No among Yes/No rows): India 2% · Guatemala 3% · Malawi 6% · Zambia 8% · Kenya 9% · Ethiopia 11% · Rwanda 15% · CAR 16% · Uganda 17% · Liberia 17% · South Sudan 20% · Ghana 20% · Bangladesh 20% · Zimbabwe 21% · Eswatini 23% · Sierra Leone 26% · Haiti 33% · Nigeria 38% · Tanzania 43%

## Columns that leak the target. Drop these before modelling
| Column | Why |
|---|---|
| `rehab_priority` | only filled when status_id = No |
| `pop_who_would_gain_access` | only filled when status_id = No |
| `water_point_population`, `crucialness_score`, `pressure_score` | computed from which nearby points are working; median ~2× higher for broken points |
| `water_point_history` | JSON that contains `status_id` itself |
| `status`, `status_clean` | raw/cleaned versions of the target |

## Columns to drop (not features)
IDs / admin: `row_id`, `wpdx_id`, `location_id`, `activity_id`, `scheme_id`, `count`, `latest_record` (all True), `created_timestamp`, `updated_timestamp`, `new georeferenced column`, `lat_lon_deg`, `data_lnk`, `public_data_source`, `orig_lnk`, `dataset_title`, `converted`.
Privacy: `photo_lnk` (photos may show people) and `notes` (free text). Drop them, or keep only a derived "has photo" / "has notes" flag. Mention this in the GDPR section.
Near-empty: `rehab_year`, `rehabilitator` (99.9% null), `fecal_coliform_value` (99.0%), `fecal_coliform_presence` (97.6%).
`facility_type`: 440,093 of 440,270 are "Improved", so it carries almost no information.

## Candidate features (~25)
`source`, `lat_deg`, `lon_deg`, `report_date` (→ age at survey, survey year), `water_source_clean`, `water_source_category`, `water_tech_clean`, `water_tech_category`, `clean_country_name`, `clean_adm1`, `clean_adm2`, `install_year`, `installer`, `management_clean`, `pay_clean`, `subjective_quality_clean`, `distance_to_primary_road`, `distance_to_secondary_road`, `distance_to_tertiary_road`, `distance_to_city`, `distance_to_town`, `local_population_1km`, `usage_capacity`, `is_urban`, `cluster_size`, `is_duplicate`.

## Quality issues to handle (good material for the data-prep marks)
- Raw headers carry a `#` prefix (`#status_id`, `#install_year`, …), except `row_id`. Normalise with `df.columns = df.columns.str.lstrip('#').str.strip().str.lower()`. Names in these notes are post-normalisation.
- `install_year` ranges 1900–**2050**; 526 installs are dated after the survey date.
- `is_duplicate` = True for 25,640 rows.
- Missing: installer 84.1% · pay_clean 56.8% · subjective_quality_clean 65.1% · management_clean 37.6% · install_year 34.2% · water_tech_clean 20.6% · local_population_1km 10.0% · water_source_clean 4.3%.
- Raw `status` has 9,331 distinct free-text values; raw `water_tech` 1,168; raw `pay` 528.
- `report_date` format: `MM/DD/YYYY hh:mm:ss AM` → parse with `format='%m/%d/%Y %I:%M:%S %p'`.
- Tanzania-only modelling = the DrivenData "Pump it Up" benchmark. Avoid making it the focus.

## Licence & citation
- WPdx publishes its country datasets on HDX under **CC BY-SA**. Providers license data to WPdx under **CC BY 4.0** (WPdx User Guide, Data Provider Agreement).
- Share-alike: any cleaned dataset we publish in the repo must be released under CC BY-SA too.
- Cite: Water Point Data Exchange (WPdx+), Global Water Challenge, retrieved <date in meta.json>, https://data.waterpointdata.org/dataset/eqje-vguj
