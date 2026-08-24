import gzip
import shutil
from pathlib import Path
import pandas as pd
import gc
import re

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "Data"
output_dir = DATA_DIR / "extracted_sensor_csvs"
output_dir.mkdir(exist_ok=True)

clean_meta_sensor = pd.read_csv(DATA_DIR/"output_meta_data/cleaned_sensor_data.csv")

# Extract the unique sensorid to read specific .gz files with the sensorids
sensor_ids = set(clean_meta_sensor["sensorid"].astype(str).unique())

def extract_gz_files():
    selected_files = []

    for gz_file in DATA_DIR.rglob("*.csv.gz"):
        file_name = gz_file.name
        for sid in sensor_ids:
            if f"sensor{sid}" in file_name:
                selected_files.append(gz_file)
                break

    print(f"Found {len(selected_files)} matching files")

    for gz_file in selected_files:
        out_file = output_dir / gz_file.name.replace(".csv.gz", ".csv")

        with gzip.open(gz_file, "rb") as f_in, open(out_file, "wb") as f_out:
            shutil.copyfileobj(f_in, f_out)

        print(f"Extracted: {out_file}")



extract_gz_files()