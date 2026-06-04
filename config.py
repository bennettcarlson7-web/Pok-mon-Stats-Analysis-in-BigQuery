import os

from dotenv import load_dotenv

load_dotenv()

PROJECT_ID = os.getenv("GCP_PROJECT_ID", "your-gcp-project-id")
DATASET_ID = os.getenv("BQ_DATASET_ID", "pokemon_analysis")
TABLE_ID = os.getenv("BQ_TABLE_ID", "pokemon")
PARTITIONED_TABLE_ID = os.getenv("BQ_PARTITIONED_TABLE_ID", "pokemon_by_type")
CSV_PATH = os.getenv("POKEMON_CSV_PATH", "pokemon.csv")
LOCATION = os.getenv("BQ_LOCATION", "US")
