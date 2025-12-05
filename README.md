# DataFlow_Individual

Detta är mitt individuella projekt.
Jag har byggt en automatiserad pipeline som hämtar jobbannonser från Arbetsförmedlingen (JobTech API), tvättar datan och visar upp den i en dashboard.

## Vad gör projektet?
1.  **Hämtar data:** Jag använder biblioteket `dlt` för att hämta annonser för tre yrkeskategorier (Hotell, Transport, Försäljning).
2.  **Sparar data:** Allt sparas i en `DuckDB` databas.
3.  **Tvättar data:** Jag använder `dbt` för att modellera datan (Star Schema) och ta bort dubbletter.
4.  **Styr flödet:** `Dagster` används för att köra allt i rätt ordning.
5.  **Visar data:** En `Streamlit`dashboard visar grafer över var jobben finns.

## Teknikstack
*   **Python** (3.12.6)
*   **dlt** (Data Load Tool) - För att hämta data enkelt.
*   **dbt** (Data Build Tool) - För att transformera SQL.
*   **Dagster** - För orkestrering (Software defined Assets).
*   **DuckDB** - Snabb databas som körs lokalt/i fil.
*   **Azure** - Hela lösningen körs i molnet (Container Instances).

## Hur man kör koden

### Lokalt (på din dator)
Först, installera allt som behövs:
```bash
pip install -r requirements.txt
```

Starta Dagster (Pipelinen):
```bash
dagster dev -f dagster_backup.py
```

Starta Dashboarden:
```bash
streamlit run dashboard.py
```

### Deploy till Azure
Jag har skapat ett script som heter `deploy.sh` som gör allt automatiskt.
Det bygger Docker images och laddar upp dem till Azure.

```bash
sh deploy.sh
```

## Projektstruktur
*   `job_ads_dbt/` - Här ligger alla mina dbt-modeller (SQL-filer).
*   `dagster_backup.py` - Huvudfilen för Dagster pipelinen.
*   `load_job_ads_dlt.py` - Skriptet som hämtar data från API:et.
*   `dashboard.py` - Koden för Streamlit appen.
*   `deploy.sh` - Skriptet för att deploya till Azure.
*   `requirements.txt` - Lista på alla Python-paket som behövs.
*   `Dockerfile.*` - Recept för att bygga containrarna.


