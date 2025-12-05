-- Dimension: Arbetsgivare
WITH distinct_employers AS (
    SELECT DISTINCT employer 
    FROM {{ ref('stg_job_ads') }}
    WHERE employer IS NOT NULL
)
SELECT
    ROW_NUMBER() OVER (ORDER BY employer) as employer_key,
    employer
FROM distinct_employers
