# Kostnadsuppskattning (Azure)

Denna kalkyl baseras på en serverless-arkitektur i Azure (Sweden Central) som körs 24/7.

## Sammanfattning
| Resurs | Typ | Specifikation | Månadskostnad (Est.) |
| :--- | :--- | :--- | :--- |
| **Compute (Pipeline)** | Azure Container Instances | 1 vCPU, 1.5 GB RAM | ~$40.00 |
| **Compute (Dashboard)** | Azure Container Instances | 1 vCPU, 1.5 GB RAM | ~$40.00 |
| **Registry** | Azure Container Registry | Basic Tier | ~$5.00 |
| **Storage** | Azure Files (Storage Account) | Transaction Optimized (5GB) | ~$1.00 |
| **Totalt** | | | **~$86.00 / månad** |

---

## Detaljerad Utträkning

### 1. Azure Container Instances (ACI)
Vi kör två separata containrar. Priserna är baserade på "Linux" i regionen Sweden Central.

#### A. Pipeline Container (Dagster)
*   **CPU:** 1 vCPU
*   **RAM:** 1.5 GB
*   **Drifttid:** 730 timmar/månad (24/7)
*   **Kostnad:** ~$40.00

#### B. Dashboard Container (Streamlit)
*   **CPU:** 1 vCPU
*   **RAM:** 1.5 GB
*   **Drifttid:** 730 timmar/månad (24/7)
*   **Kostnad:** ~$40.00

### 2. Azure Container Registry (ACR)
För att lagra våra Docker-images.
*   **Nivå:** Basic
*   **Kostnad:** Fast pris ca **$5.00 / månad**.

### 3. Storage (Azure Files)
För att lagra DuckDB-databasen så att båda containrarna kommer åt den.
*   **Data:** < 1 GB (men vi räknar högt på 5 GB).
*   **Transaktioner:** Läs/skriv operationer mot databasen.
*   **Kostnad:** Ca **$1.00 / månad**.

## Optimering (Hur kan vi sänka kostnaden?)
Detta är en "alltid på" lösning. För att spara pengar kan vi:
1.  **Stänga av Pipelinen:** Pipelinen behöver egentligen bara köra när den ska hämta data (t.ex. 1 timme per natt). Om vi använder Azure Logic Apps eller Automation för att starta/stoppa den kan vi sänka kostnaden för pipelinen från $40 till ca $2.
2.  **Stänga av Dashboarden:** Om ingen använder den på natten kan vi stänga ner den 12 timmar/dygn och halvera den kostnaden.

**Potentiell optimerad kostnad:** ~$25 - $30 / månad.
