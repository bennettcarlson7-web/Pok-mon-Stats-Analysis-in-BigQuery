"""Step 5: Python automation for BigQuery Pokemon analysis."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd
from google.api_core.exceptions import Conflict, NotFound
from google.cloud import bigquery

from config import (
    CSV_PATH,
    DATASET_ID,
    LOCATION,
    PARTITIONED_TABLE_ID,
    PROJECT_ID,
    TABLE_ID,
)


def create_dataset(client: bigquery.Client) -> None:
    dataset_ref = bigquery.Dataset(f"{PROJECT_ID}.{DATASET_ID}")
    dataset_ref.location = LOCATION
    dataset_ref.description = "Pokemon stats analysis dataset"

    try:
        client.create_dataset(dataset_ref)
        print(f"Created dataset: {PROJECT_ID}.{DATASET_ID}")
    except Conflict:
        print(f"Dataset already exists: {PROJECT_ID}.{DATASET_ID}")


def load_csv_to_bigquery(client: bigquery.Client, csv_path: Path) -> None:
    if not csv_path.exists():
        raise FileNotFoundError(
            f"CSV not found at {csv_path}. Run: python download_dataset.py"
        )

    table_ref = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"
    job_config = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.CSV,
        skip_leading_rows=1,
        autodetect=True,
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
    )

    with csv_path.open("rb") as source_file:
        job = client.load_table_from_file(source_file, table_ref, job_config=job_config)

    job.result()
    table = client.get_table(table_ref)
    print(f"Loaded {table.num_rows} rows into {table_ref}")


def create_partitioned_table(client: bigquery.Client) -> None:
    query = f"""
    CREATE OR REPLACE TABLE `{PROJECT_ID}.{DATASET_ID}.{PARTITIONED_TABLE_ID}`
    PARTITION BY RANGE_BUCKET(
      Generation,
      GENERATE_ARRAY(1, 7, 1)
    )
    CLUSTER BY pokemon_type
    AS
    SELECT
      `#` AS pokedex_number,
      Name,
      pokemon_type,
      HP,
      Attack,
      Defense,
      `Sp. Atk` AS sp_atk,
      `Sp. Def` AS sp_def,
      Speed,
      Total,
      Generation,
      Legendary
    FROM `{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}`,
    UNNEST([`Type 1`, `Type 2`]) AS pokemon_type
    WHERE pokemon_type IS NOT NULL
    """
    client.query(query).result()
    print(f"Created partitioned table: {PROJECT_ID}.{DATASET_ID}.{PARTITIONED_TABLE_ID}")


def run_query(client: bigquery.Client, name: str, sql: str) -> pd.DataFrame:
    print(f"\n--- {name} ---")
    df = client.query(sql).to_dataframe()
    print(df.to_string(index=False))
    return df


def run_all_queries(client: bigquery.Client) -> None:
    queries = {
        "Query 1: Top 10 Strongest by Attack": f"""
            SELECT Name, `Type 1` AS primary_type, Attack, HP, Total, Legendary
            FROM `{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}`
            ORDER BY Attack DESC
            LIMIT 10
        """,
        "Query 2: Average HP by Type": f"""
            SELECT pokemon_type, ROUND(AVG(HP), 2) AS avg_hp, COUNT(*) AS pokemon_count
            FROM `{PROJECT_ID}.{DATASET_ID}.{PARTITIONED_TABLE_ID}`
            GROUP BY pokemon_type
            ORDER BY avg_hp DESC
        """,
        "Query 3: Legendary Count by Generation": f"""
            SELECT
              Generation,
              COUNTIF(Legendary) AS legendary_count,
              COUNT(*) AS total_pokemon
            FROM `{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}`
            GROUP BY Generation
            ORDER BY Generation
        """,
        "Query 4: Partitioned Query (Gen 1 Fire)": f"""
            SELECT Name, pokemon_type, Attack, HP, Generation, Legendary
            FROM `{PROJECT_ID}.{DATASET_ID}.{PARTITIONED_TABLE_ID}`
            WHERE Generation = 1
              AND pokemon_type = 'Fire'
            ORDER BY Attack DESC
        """,
    }

    for name, sql in queries.items():
        run_query(client, name, sql)


def explore_tables(client: bigquery.Client) -> None:
    print("\n--- Table Exploration ---")
    for table_name in (TABLE_ID, PARTITIONED_TABLE_ID):
        table_ref = f"{PROJECT_ID}.{DATASET_ID}.{table_name}"
        try:
            table = client.get_table(table_ref)
        except NotFound:
            print(f"Table not found: {table_ref}")
            continue

        print(f"\n{table_ref}")
        print(f"  Rows: {table.num_rows:,}")
        print(f"  Size: {table.num_bytes:,} bytes")
        print("  Schema:")
        for field in table.schema:
            print(f"    - {field.name}: {field.field_type}")


def setup(client: bigquery.Client, args: argparse.Namespace) -> None:
    create_dataset(client)
    load_csv_to_bigquery(client, Path(args.csv))
    create_partitioned_table(client)
    explore_tables(client)
    if args.run_queries:
        run_all_queries(client)


def resolve_project_id(cli_project_id: str) -> str:
    project_id = cli_project_id or PROJECT_ID
    if project_id == "your-gcp-project-id":
        raise ValueError(
            "Set GCP_PROJECT_ID in .env or pass --project-id. "
            "Authenticate with: gcloud auth application-default login"
        )
    return project_id


def main() -> None:
    parser = argparse.ArgumentParser(description="Pokemon BigQuery automation")
    parser.add_argument("--project-id", default=None, help="GCP project ID")
    parser.add_argument("--csv", default=CSV_PATH, help="Path to pokemon.csv")
    parser.add_argument(
        "--run-queries", action="store_true", help="Run all analysis queries after setup"
    )
    args = parser.parse_args()

    try:
        project_id = resolve_project_id(args.project_id)
        client = bigquery.Client(project=project_id, location=LOCATION)

        # Patch module-level PROJECT_ID so query builders use the resolved value.
        import config

        config.PROJECT_ID = project_id
        globals()["PROJECT_ID"] = project_id

        setup(client, args)
        print("\nSetup complete.")
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
