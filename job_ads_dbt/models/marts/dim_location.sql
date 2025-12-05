-- Dimension: Kommuner
WITH distinct_locations AS (
    SELECT DISTINCT municipality 
    FROM {{ ref('stg_job_ads') }}
    WHERE municipality IS NOT NULL
)
SELECT
    ROW_NUMBER() OVER (ORDER BY municipality) as location_key,
    municipality
FROM distinct_locations
