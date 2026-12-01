# Tunisia's Water Reserves: Data Visualization Final Project

Which regions run out of water first, and is this year worse than last?
A Power BI project on 36 Tunisian dams, daily from 15 July to 12 October 2025,
with daily weather (Open-Meteo) and the yearly stock of 8 Bizerte dams (2020 to 2024).

Tunis Business School, Data Visualization & Dashboard Design, 2026/27.
Team: Fatma Hamdi, Tasnim Cherif, Mohammed Amine Saidi. Supervisor: Ghada Ben Belgacem.

## Contents

| Folder | What it holds |
|---|---|
| `data/raw/` | The four source files as received (data.gov.tn, Open-Meteo, Bizerte open data). |
| `data/clean/` | Cleaned tables produced by `scripts/clean_data.py`. |
| `scripts/` | `clean_data.py`: pandas version of the Power Query cleaning steps. |
| `powerbi/` | `Tunisia_Dam_Storage_Dashboards_2025.pbix`, the final dashboard. `Data_Viz_project_original_draft.pbix` is the earlier draft, kept for reference. |
| `docs/` | Project report, final presentation, data cleaning steps, and measures list (PDF). |

## Data model

Star schema: `dim_dam` (36 dams) and `Dim_Date` (marked as the date table) filter three facts.

| Table | Grain | Rows |
|---|---|---|
| Fact_DailyStorage | dam x day | 3,132 |
| Fact_Weather | dam x day | 4,032 |
| Fact_DamYearly | Bizerte dam x year | 48 |
| dim_dam | dam | 36 |
| Dim_Date | day | 365 (2025) |

All relationships are one-to-many with single-direction filtering.

## Key measures

Stock (Mm3), Capacity (Mm3), Fill Rate %, Stock LY (Mm3), Stock YoY %, Stock Same Dams (Mm3),
Stock Avg 2021-24 (Mm3), Stock vs Avg %, Fill Rate Target, Fill Rate vs Target (pts),
Dams Below Target, Inflow MTD (Mm3), Stock 7-Day Avg (Mm3), Avg Rainfall per Dam (mm),
plus Dam Count and Storage Rows as data checks.
Full DAX and definitions: `docs/DataViz_Measures.pdf`.

Reference values on 12 October 2025: stock 645.88 Mm3, capacity 2,366.63 Mm3, fill rate 27.3%.

## How to reproduce

1. Cleaning (Python 3.9+ with pandas):
   ```
   pip install pandas
   python scripts/clean_data.py
   ```
   This writes the cleaned tables to `data/clean/` and checks the totals above.
2. Dashboard: open `powerbi/Tunisia_Dam_Storage_Dashboards_2025.pbix` in Power BI Desktop
   and refresh. Point the data source to `data/raw/` or `data/clean/` if the path differs.

## Sources

- data.gov.tn: daily dam situation and dam list (DGBGTH), governorate boundaries
- Open-Meteo Historical Weather API
- Bizerte governorate open data: large dams yearly stock

All data is public open data with no personal information.
