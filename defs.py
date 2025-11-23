from dagster import job, op, Definitions
import subprocess
import os

@op(name="extract_and_load_op")
def extract_and_load():
    print("--- Startar DLT-pipelinen (load_job_ads_dlt.py) ---")
    subprocess.run(["python", "load_job_ads_dlt.py"], check=True)
    return True

@op(name="transform_data_op")
def transform_data(start_signal): 
    print("--- Startar dbt-transformation (dbt run) ---")
    
    # Kör från rätt directory
    result = subprocess.run(
        ["dbt", "run", "--project-dir", "job_ads_dbt"],
        capture_output=True,
        text=True,
        cwd=os.path.dirname(os.path.abspath(__file__))  # Kör från samma mapp som defs.py
    )
    
    # Visa output
    print(result.stdout)
    
    # Om fel, visa det
    if result.returncode != 0:
        print("DBT ERROR:")
        print(result.stderr)
        raise Exception(f"DBT failed with exit code {result.returncode}")
    
    print("--- dbt-transformation klar ---")

@job(name="job_ads_etl_pipeline")
def job_ads_etl_pipeline():
    transform_data(start_signal=extract_and_load())

defs = Definitions(
    jobs=[job_ads_etl_pipeline]
)

# dagster dev -f defs.py