# MR.POLURU — UK Road Safety & KSI Risk Analysis (DfT STATS19, 2025)

End-to-end exploratory data analysis, schema/data-quality auditing, and Killed-or-Seriously-Injured (KSI) risk modeling across **101,525 UK police-reported road collisions** (`collisions_2025.csv`).

## Executive Summary & Key Findings
While high-traffic urban streets generate the majority of collision volume, **severity and lethality concentrate on unlit, rural 60 mph single carriageways**:

| Dimension | Highest Volume | Highest Lethality / KSI | Key Takeaway |
| :--- | :--- | :--- | :--- |
| **Area Type** | Urban: 67,148 (66.14%) | Rural: 30.88% KSI / 2.71% Fatal | Rural crashes are **3.47x more fatal** than urban (0.78%). |
| **Speed Limit** | 30 mph: 49,673 (48.93%) | 60 mph: 36.38% KSI / 3.70% Fatal | 60 mph roads caused **470 fatal crashes** (highest of any speed). |
| **Lighting** | Daylight: 72,814 (71.72%) | No lighting: 36.29% KSI / 4.72% Fatal | Unlit darkness is **3.9x more fatal** per crash than daylight. |
| **Road Type** | Single carriageway (73.04%) | Single carriageway (27.93% KSI) | Roundabouts have the lowest KSI rate (**19.47%**). |
| **Seasonality** | November: 9,188 (9.05%) | August: 28.67% KSI / 1.70% Fatal | Volume peaks in late autumn; lethality peaks in August. |

## Data Quality Audit
- **Integrity:** 101,525 rows, 44 columns, 0 duplicate rows, 0 duplicate `accident_index` IDs.
- **CRaSH Schema Migration:** Routed geographic aggregation to `local_authority_ons_district` (0% missing) after auditing legacy `-1` missing codes in deprecated columns.

## Visual Analysis & Risk Profiles

### Volume vs. Lethality by Speed Limit
![Volume vs KSI by Speed Limit](outputs/chart_ksi_by_speed_limit.png)

### Lighting Condition Severity Multiplier
![KSI Rate by Lighting](outputs/chart_ksi_by_lighting.png)

### 24-Hour Collision Volume vs. KSI Rate
![24-Hour Risk Profile](outputs/chart_hourly_volume_vs_ksi.png)

## Policy & Infrastructure Recommendations
- **Target Rural 60 mph Single Carriageways:** Focus average-speed enforcement, high-friction surfacing, and bend hazard signage on rural 60 mph routes, which generate the highest fatal crash count (470) despite carrying lower traffic volume than 30 mph urban streets.
- **Unlit Nighttime Visibility Upgrades:** Prioritize solar road studs, reflective carriageway markings, and junction illumination on unlit rural corridors where fatality rates spike to **4.72%** (3.9x daylight).
- **Late-Night Enforcement Windows:** Align road policing patrols with overnight hours (00:00–04:59) when collision volume drops but KSI severity peaks.
