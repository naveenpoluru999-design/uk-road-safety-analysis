# MR.POLURU — UK Road Safety Analysis Report
**Source File:** `collisions_2025.csv`
**Total Collision Records:** 101,525
**Total Columns Audited:** 44
**Exact Duplicate Rows:** 0
**Duplicate Collision Index IDs:** 0

## Key Breakdown Highlights (Verified from Dataset)
### 1. Collision Severity
- **Fatal**: 1,453 (1.43%)
- **Serious**: 25,191 (24.81%)
- **Slight**: 74,881 (73.76%)

### 2. Peak Day of Week
- Highest collision day: **Friday** (16,811 collisions, 16.56%)

## Output Files Generated
- `01_column_audit.csv` — Schema, missingness (`NaN` and DfT `-1` codes), and cardinality
- `02_severity_summary.csv` & `chart_severity.png`
- `03_weekday_summary.csv` & `chart_weekday.png`
- `04_weather_summary.csv`
- `05_road_surface_summary.csv`
- `06_speed_limit_summary.csv` & `chart_speed_limit.png`
- `07_urban_rural_summary.csv`
- `07_hourly_collisions.csv` & `chart_hourly_collisions.png`