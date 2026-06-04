"""Step 1: Download the Pokemon dataset from Kaggle or a public mirror."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

import requests

KAGGLE_DATASET = "abcsds/pokemon"
MIRROR_URL = (
    "https://raw.githubusercontent.com/adamerose/datasets/master/pokemon.csv"
)


def download_from_kaggle(output_dir: Path) -> Path:
    username = os.getenv("KAGGLE_USERNAME")
    api_key = os.getenv("KAGGLE_KEY")

    if not username or not api_key:
        raise ValueError(
            "Kaggle credentials not found. Set KAGGLE_USERNAME and KAGGLE_KEY "
            "in .env, or use --source mirror."
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            sys.executable,
            "-m",
            "kaggle",
            "datasets",
            "download",
            "-d",
            KAGGLE_DATASET,
            "-p",
            str(output_dir),
            "--unzip",
        ],
        check=True,
    )

    csv_files = list(output_dir.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError("Kaggle download completed but no CSV was found.")

    source = csv_files[0]
    target = output_dir / "pokemon.csv"
    if source.name.lower() != "pokemon.csv":
        shutil.move(source, target)
    return target


def download_from_mirror(output_path: Path) -> Path:
    response = requests.get(MIRROR_URL, timeout=30)
    response.raise_for_status()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(response.content)
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Download Pokemon CSV dataset")
    parser.add_argument(
        "--output",
        default="pokemon.csv",
        help="Output path for pokemon.csv (default: pokemon.csv)",
    )
    parser.add_argument(
        "--source",
        choices=["kaggle", "mirror"],
        default="mirror",
        help="Download from Kaggle (requires API key) or public mirror",
    )
    args = parser.parse_args()
    output_path = Path(args.output)

    try:
        if args.source == "kaggle":
            path = download_from_kaggle(output_path.parent)
            print(f"Downloaded from Kaggle: {path}")
        else:
            path = download_from_mirror(output_path)
            print(f"Downloaded from mirror: {path} ({path.stat().st_size:,} bytes)")
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
