-- 1. Speed Limit x Urban/Rural KSI Risk Matrix
SELECT urban_or_rural_area_label AS area_type, speed_limit,
       COUNT(*) AS collisions, SUM(is_fatal) AS fatal, SUM(is_ksi) AS ksi,
       ROUND(100.0 * SUM(is_fatal) / COUNT(*), 2) AS fatal_pct,
       ROUND(100.0 * SUM(is_ksi) / COUNT(*), 2) AS ksi_pct
FROM clean_collisions_2025_bi
WHERE urban_or_rural_area_label IN ('Urban', 'Rural')
GROUP BY 1, 2 ORDER BY 1, 2;

-- 2. Top 10 Highest-KSI Local Authorities (Min 250 Collisions)
SELECT local_authority_ons_district AS ons_code, COUNT(*) AS collisions,
       SUM(is_ksi) AS ksi, ROUND(100.0 * SUM(is_ksi) / COUNT(*), 2) AS ksi_pct,
       RANK() OVER (ORDER BY 100.0 * SUM(is_ksi) / COUNT(*) DESC) AS risk_rank
FROM clean_collisions_2025_bi
GROUP BY 1 HAVING COUNT(*) >= 250
ORDER BY risk_rank LIMIT 10;
