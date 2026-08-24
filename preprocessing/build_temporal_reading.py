import pandas as pd
from pathlib import Path
import re
import gc

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "Data"
output_dir = DATA_DIR / "extracted_sensor_csvs"

cutoff = pd.Timestamp("2018-05-23")
temporal_sensor_reading = []

def read_sensor():
    ""
    for csv_file in sorted(output_dir.glob("*.csv")):
        df = pd.read_csv(csv_file)

        name = csv_file.stem

        # extract romm identifier
        roomid = name.split("_")
        roomid = re.sub(r"\D", "", roomid[1])

        # extract sensor ID from filename, e.g. ...sensor1216...
        
        sensor_id = None
        if "sensor" in name:
            sensor_id = name.split("sensor", 1)[1].split("_", 1)[0]

        if sensor_id is None:
            continue

        # choose the value column
        value_col = "reading" if "reading" in df.columns else df.columns[1]

        # keep only timestamp column and value column
        df = df[[df.columns[0], value_col]].copy()

        # rename to standard names
        df.columns = ["timestamp", "reading"]

        # convert timestamp
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
        df = df.dropna(subset=["timestamp"])

        # keep only values before 23 May 2018
        df = df[df["timestamp"] < cutoff].copy()

        # add date parts
        df["year"] = df["timestamp"].dt.year
        df["month"] = df["timestamp"].dt.month
        df["day"] = df["timestamp"].dt.day

        # add sensor_id
        df["sensor_id"] = int(sensor_id[:5])
        df["roomid"] = int(roomid)

        # group by day and calculate mean
        summary = (
            df.groupby(["roomid", "year", "month", "day"], as_index=False)["reading"]
            .mean()
            .rename(columns={"reading": "mean_reading"})
        )

        temporal_sensor_reading.append(summary)

        # free memory
        del df
        gc.collect()

    # temporal_sensor_reading.to_csv(DATA_DIR/"temporal/temporal.csv", index=False)
    return temporal_sensor_reading


temporal_sensor_reading = read_sensor()

# stack all summaries together
temporal_sensor_reading = pd.concat(temporal_sensor_reading, ignore_index=True)

# optional sort
temporal_sensor_reading = temporal_sensor_reading.sort_values(["roomid", "year", "month", "day"]).reset_index(drop=True)

temporal_sensor_reading.to_csv("sensor_mean_reading.csv", index=False)

print(temporal_sensor_reading.head())