from dagster import AssetExecutionContext, Definitions, asset, file_relative_path, multi_asset, AssetSpec, AssetKey
from dagster_dbt import DbtCliResource, dbt_assets, DbtProject
import subprocess
import os

# Define the dbt project path
DBT_PROJECT_DIR = file_relative_path(__file__, "job_ads_dbt")
DBT_PROFILES_DIR = file_relative_path(__file__, "job_ads_dbt")

# Define the dbt project resource
dbt_project = DbtProject(
    project_dir=DBT_PROJECT_DIR,
    packaged_project_dir=file_relative_path(__file__, "job_ads_dbt"),
    profiles_dir=DBT_PROFILES_DIR,
)

@multi_asset(
    specs=[
        AssetSpec(key=AssetKey(["job_ads_dataset", "job_ads_hotell_restaurang"])),
        AssetSpec(key=AssetKey(["job_ads_dataset", "job_ads_transport"])),
        AssetSpec(key=AssetKey(["job_ads_dataset", "job_ads_f_rs_ljning"])),
    ],
    compute_kind="python"
)
def job_ads_raw_data(context: AssetExecutionContext):
    """
    Extracts job ads data from JobTech API and loads it into DuckDB using DLT.
    Produces the raw tables that dbt uses as sources.
    """
    context.log.info("Starting DLT pipeline...")
    
    # Run the DLT script
    result = subprocess.run(
        ["python", "load_job_ads_dlt.py"], 
        check=True,
        capture_output=True,
        text=True,
        cwd=os.path.dirname(os.path.abspath(__file__))
    )
    
    context.log.info(result.stdout)
    
    # Since we don't return specific materializations for each key here (simplification),
    # Dagster will assume all specs were materialized if the function succeeds.
    return None

@dbt_assets(manifest=dbt_project.manifest_path)
def dbt_job_ads_models(context: AssetExecutionContext, dbt: DbtCliResource):
    # Run dbt build
    yield from dbt.cli(["build", "--profiles-dir", DBT_PROFILES_DIR], context=context).stream()

defs = Definitions(
    assets=[job_ads_raw_data, dbt_job_ads_models],
    resources={
        "dbt": DbtCliResource(project_dir=dbt_project),
    },
)
#dagster dev -f dagster_backup.py