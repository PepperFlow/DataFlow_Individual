import dlt
import requests
import os

@dlt.source
def jobtech_source(occupation: str):
    @dlt.resource(name=f"job_ads_{occupation}", write_disposition="replace")
    def job_ads():
        # Use the JobSearch API
        url = "https://jobsearch.api.jobtechdev.se/search"
        
        # Search parameters
        params = {"q": occupation, "limit": 100}
        
        headers = {"accept": "application/json"}
        
        resp = requests.get(url, params=params, headers=headers)
        resp.raise_for_status()
        
        data = resp.json()
        
        for ad in data.get("hits", []):
            # Extract relevant fields
            title = ad.get("headline")
            employer_name = ad.get("employer", {}).get("name")
            
            municipality = None
            workplace_address = ad.get("workplace_address", {})
            if workplace_address:
                municipality = workplace_address.get("municipality")
            
            yield {
                "title": title,
                "employer": employer_name,
                "municipality": municipality,
                "occupation": occupation
            }
            
    return job_ads

if __name__ == "__main__":
    # Use DUCKDB_PATH env var if set, otherwise default
    db_path = os.getenv("DUCKDB_PATH", "job_ads_pipeline.duckdb")
    
    # Configure the destination with the path
    destination = dlt.destinations.duckdb(credentials=f"duckdb:///{db_path}")

    pipeline = dlt.pipeline(
        pipeline_name="job_ads_pipeline",
        destination=destination,
        dataset_name="job_ads_dataset"
    )

    # We keep the same occupation categories to match dbt models
    occupations = ["hotell restaurang", "transport", "försäljning"]
    
    for occ in occupations:
        print(f"Hämtar annonser för: {occ}")
        src = jobtech_source(occ)
        pipeline.run(src)

    print("DLT-körning klar. Fil: job_ads_pipeline.duckdb")
