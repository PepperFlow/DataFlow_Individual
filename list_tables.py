import duckdb
con = duckdb.connect('data_warehouse/job_ads_pipeline.duckdb', read_only=True)
print("Schemas:", con.execute("SELECT schema_name FROM information_schema.schemata").fetchall())
try:
    print("Tables in job_ads_dataset:", con.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='job_ads_dataset'").fetchall())
except Exception as e:
    print(e)
