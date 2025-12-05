import duckdb
import pandas as pd

try:
    con = duckdb.connect('job_ads_pipeline.duckdb', read_only=True)
    query = """
        SELECT
            f.title as Titel,
            e.employer as Arbetsgivare,
            l.municipality as Kommun,
            o.occupation_field as Yrkesområde
        FROM fact_job_ads f
        LEFT JOIN dim_occupation o ON f.occupation_key = o.occupation_key
        LEFT JOIN dim_location l ON f.location_key = l.location_key
        LEFT JOIN dim_employer e ON f.employer_key = e.employer_key
        LIMIT 5
    """
    df = con.execute(query).df()
    print("Verification Successful:")
    print(df)
except Exception as e:
    print(f"Verification Failed: {e}")
