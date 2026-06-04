# Pokémon Stats Analysis in BigQuery

Upload a Pokémon dataset to BigQuery, explore tables, partition by type, and run analytical queries.

**Dataset source:** [Kaggle – Pokemon Dataset](https://www.kaggle.com/datasets/abcsds/pokemon) (`abcsds/pokemon`)

## Prerequisites

- Python 3.10+
- A [Google Cloud project](https://console.cloud.google.com/) with BigQuery enabled
- [Google Cloud SDK](https://cloud.google.com/sdk/docs/install) authenticated:
  ```bash
  gcloud auth application-default login
  ```
- (Optional) [Kaggle API credentials](https://www.kaggle.com/settings) for direct Kaggle download

## Project Structure

```
├── pokemon.csv                    # Dataset (800 Pokémon)
├── download_dataset.py            # Step 1: Download CSV
├── main.py                        # Step 5: Full BigQuery automation
├── config.py                      # Project/dataset configuration
├── setup/
│   ├── 01_create_dataset.sql      # Step 2: Create dataset
│   └── 02_create_partitioned_table.sql  # Partition by Generation, cluster by type
└── queries/
    ├── 01_top_10_strongest_by_attack.sql
    ├── 02_avg_hp_by_type.sql
    ├── 03_legendary_count_by_generation.sql
    └── 04_partitioned_query_example.sql
```

## Step 1: Get the Dataset

**Option A – Kaggle (recommended):**

```bash
pip install -r requirements.txt
copy .env.example .env
# Add KAGGLE_USERNAME and KAGGLE_KEY to .env
python download_dataset.py --source kaggle
```

**Option B – Public mirror (same schema as Kaggle):**

```bash
python download_dataset.py --source mirror
```

This saves `pokemon.csv` with columns: `#`, `Name`, `Type 1`, `Type 2`, `Total`, `HP`, `Attack`, `Defense`, `Sp. Atk`, `Sp. Def`, `Speed`, `Generation`, `Legendary`.

## Step 2: Create a BigQuery Dataset

Run in the [BigQuery console](https://console.cloud.google.com/bigquery) or via SQL:

```sql
-- Replace YOUR_PROJECT_ID
CREATE SCHEMA IF NOT EXISTS `YOUR_PROJECT_ID.pokemon_analysis`
OPTIONS (location = 'US');
```

## Step 3: Upload CSV to BigQuery

**Console:** BigQuery → Create table → Upload → select `pokemon.csv` → dataset `pokemon_analysis` → table `pokemon` → Auto-detect schema.

**Python (automated):**

```bash
copy .env.example .env
# Set GCP_PROJECT_ID in .env
python main.py --run-queries
```

## Step 4: Create Queries

Replace `YOUR_PROJECT_ID` in the SQL files under `queries/`, or run them via `python main.py --run-queries`.

| Query | Description |
|-------|-------------|
| **Query 1** | Top 10 strongest Pokémon by `Attack` |
| **Query 2** | Average `HP` grouped by Pokémon type (primary + secondary) |
| **Query 3** | Legendary Pokémon count by `Generation` |
| **Query 4** | Partitioned query filtering Gen 1 + Fire type |

### Partitioning by Type

The `pokemon_by_type` table unpivots `Type 1` and `Type 2` into a single `pokemon_type` column, then:

- **Partitions** by `Generation` (integer range 1–6)
- **Clusters** by `pokemon_type` for efficient type-based filtering

Query 4 demonstrates partition/cluster pruning:

```sql
SELECT Name, pokemon_type, Attack, HP
FROM `YOUR_PROJECT_ID.pokemon_analysis.pokemon_by_type`
WHERE Generation = 1
  AND pokemon_type = 'Fire'
ORDER BY Attack DESC;
```

## Step 5: Python Automation

Full pipeline (create dataset → upload CSV → build partitioned table → run queries):

```bash
pip install -r requirements.txt
python download_dataset.py
python main.py --project-id YOUR_PROJECT_ID --run-queries
```

Explore tables only:

```bash
python main.py --project-id YOUR_PROJECT_ID
```

## Verify in BigQuery Console

```sql
SELECT * FROM `YOUR_PROJECT_ID.pokemon_analysis.pokemon` LIMIT 10;
SELECT * FROM `YOUR_PROJECT_ID.pokemon_analysis.pokemon_by_type` LIMIT 10;
```

## Expected Query 1 Results (sample)

| Name | primary_type | Attack |
|------|--------------|--------|
| Mega Mewtwo X | Psychic | 190 |
| Mega Heracross | Bug | 185 |
| Kartana | Grass | 181 |
