import duckdb
import os

db_path = 'data_warehouse/job_ads_pipeline.duckdb'
if not os.path.exists(db_path):
    print(f"File not found: {db_path}")
else:
    con = duckdb.connect(db_path, read_only=True)
    try:
        print("Occupations in fact_job_ads:")
        print(con.execute("SELECT DISTINCT occupation_field FROM fact_job_ads").fetchall())
    except Exception as e:
        print(f"Error querying fact_job_ads: {e}")
        print("Trying stg_job_ads:")
        try:
            print(con.execute("SELECT DISTINCT occupation_field FROM stg_job_ads").fetchall())
        except Exception as e2:
            print(f"Error querying stg_job_ads: {e2}")
