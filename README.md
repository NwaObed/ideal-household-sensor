# IDEAL Sensor Analysis

This project analyses the IDEAL Household Energy Dataset by joining household metadata, participant survey responses, and high-frequency sensor readings into a smaller daily summary dataset for downstream analysis.

The core question behind the workflow is how indoor environmental sensor readings relate to household and room context, with a particular focus on survey responses about damp problems. The raw IDEAL data is broad and heavy: it contains metadata about homes and rooms, survey responses from participants, and many compressed time-series files from sensors installed across each home. This repository turns that material into a more usable analysis layer.

## Project Narrative

The IDEAL dataset describes real homes through three connected views:

- Metadata explains the household, rooms, participants, and sensors.
- Survey data adds self-reported context from participants, including damp-related responses.
- Sensor data records time-stamped readings from devices such as temperature, humidity, and light sensors.

The analysis begins by building a contextual table from the metadata and survey files. It keeps household, room, participant, and damp-response fields that are relevant to the study. The pipeline then limits the study population to primary participants with usable damp-response data and links those records to room-level sensors.

Once the relevant sensors are known, the project avoids processing the full sensor archive blindly. Instead, it selects only the compressed `.csv.gz` files whose filenames contain the filtered sensor IDs. Those files are extracted into a local CSV directory, then read one at a time and reduced into daily mean readings. This makes the workflow more memory-aware than concatenating all high-frequency sensor readings into one large DataFrame.

The final output, `sensor_mean_reading.csv`, gives daily room-level mean readings that can be joined back to room, home, and survey context for modelling or exploratory analysis.

## Repository Structure

```text
.
├── Data/
│   ├── meta/                         # IDEAL metadata tables
│   ├── survey/                       # Survey response table
│   ├── sensordata/                   # Raw compressed sensor CSV files
│   ├── extracted_sensor_csvs/        # Selected uncompressed sensor CSV files
│   ├── output_meta_data/             # Cleaned metadata/survey/sensor mapping
│   └── temporal/                     # Temporal output workspace
├── docs/
│   └── IDEALdata.md                  # Detailed dataset field documentation
├── extraction/
│   ├── extract_csvs.py               # Readers for survey and metadata tables
│   └── extract_gz_to_csv.py          # Selects and extracts relevant sensor archives
├── preprocessing/
│   ├── sensor_cleaning.py            # Builds cleaned metadata/survey/sensor table
│   └── build_temporal_reading.py     # Aggregates sensor readings to daily means
├── analysis.ipynb                    # Exploratory notebook
├── TECHNICAL_DOCUMENTATION.md        # Technical narrative for the workflow
└── sensor_mean_reading.csv           # Final daily mean sensor output
```

## Data Inputs

The workflow expects the IDEAL data to be available under `Data/`.

Key input files and folders are:

- `Data/meta/home.csv`
- `Data/meta/person.csv`
- `Data/meta/room.csv`
- `Data/meta/sensor.csv`
- `Data/survey/survey_responses_numeric.csv`
- `Data/sensordata/*.csv.gz`

The dataset documentation in `docs/IDEALdata.md` describes the meaning of the metadata, sensor, and survey fields.

## Pipeline

### 1. Build the cleaned sensor context table

`preprocessing/sensor_cleaning.py` loads the home, room, person, sensor, and survey tables. It selects the fields used in the analysis, keeps primary participants, removes missing or neutral damp-response entries, and filters to room sensor types used by the study:

- `temperature`
- `humidity`
- `light`

Output:

```text
Data/output_meta_data/cleaned_sensor_data.csv
```

### 2. Extract relevant sensor files

`extraction/extract_gz_to_csv.py` reads `cleaned_sensor_data.csv`, collects the relevant `sensorid` values, scans `Data/sensordata/`, and extracts only matching `.csv.gz` files.

Output:

```text
Data/extracted_sensor_csvs/*.csv
```

### 3. Aggregate daily sensor readings

`preprocessing/build_temporal_reading.py` reads each extracted CSV file, standardizes the timestamp and reading columns, parses `roomid` and `sensor_id` from the filename, filters readings before `2018-05-23`, and computes daily mean readings.

Output:

```text
sensor_mean_reading.csv
```

The final output has this structure:

```text
roomid,year,month,day,mean_reading
2403,2017,12,14,56.18478768082128
```

## Running the Workflow

Create and activate a Python environment with pandas installed. A local virtual environment may already exist in `ideal_env/`, but the pipeline itself only depends on standard library modules plus `pandas`.

From the repository root:

```bash
python preprocessing/sensor_cleaning.py
python extraction/extract_gz_to_csv.py
python preprocessing/build_temporal_reading.py
```

Run the scripts in that order because each stage depends on the output from the previous one.

## Main Outputs

### `Data/output_meta_data/cleaned_sensor_data.csv`

A filtered analysis table joining:

- home-level attributes
- room-level attributes
- primary participant information
- selected survey response fields
- sensor metadata

This file is the selection layer used to decide which sensor files should be extracted.

### `Data/extracted_sensor_csvs/`

Uncompressed CSV copies of selected raw sensor files. These are intermediate files used by the daily aggregation step.

### `sensor_mean_reading.csv`

The final daily summary table. It contains one row per room and date, with the mean sensor reading for that day.

## Design Choices

The pipeline is intentionally selective and memory-conscious. The IDEAL sensor archive can be large, and not every sensor is relevant to the damp-response analysis. By filtering through metadata first, extracting only matching sensor files, and aggregating each file before combining the summaries, the project keeps the working data small enough for local analysis.

This design also keeps the analysis reproducible: metadata and survey filtering determines the sensor selection, sensor selection determines which raw files are extracted, and the temporal aggregation produces a compact output that can be inspected, joined, or modelled later.

## Documentation

- `Edinburgh DataShare:` [IDEAL Household Energy Dataset](https://datashare.ed.ac.uk/items/15e82917-56ed-4282-99ef-7f211bf87f9d?utm_source=chatgpt.com)
- [A predictive model for damp risk in
english housing with explainable AI](https://eprints.leedsbeckett.ac.uk/id/eprint/12036/1/APredictiveModelForDampRiskInEnglishHousingWithExplainableAiPV-AZIZ.pdf).
