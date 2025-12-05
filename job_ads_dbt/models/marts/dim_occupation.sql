-- Dimension: Yrkesområden
WITH distinct_occupations AS (
    SELECT DISTINCT occupation_field 
    FROM {{ ref('stg_job_ads') }}
    WHERE occupation_field IS NOT NULL
)
SELECT
    ROW_NUMBER() OVER (ORDER BY occupation_field) as occupation_key,
    occupation_field
FROM distinct_occupations
