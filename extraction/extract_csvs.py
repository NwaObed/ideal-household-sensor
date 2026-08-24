import gzip
import shutil
from pathlib import Path
import pandas as pd
import gc
import re

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "Data"
survey_path = DATA_DIR / "survey"
meta_path = DATA_DIR / "meta"
sensor_path = DATA_DIR / "sensor"

def read_survey_responses():
    survey_responses = pd.read_csv(survey_path/"survey_responses_numeric.csv")

    return survey_responses

def read_meta_home():
    home_df = pd.read_csv(meta_path/"home.csv")

    return home_df

def read_meta_person():
    person_df = pd.read_csv(meta_path/"person.csv")

    return person_df

def read_meta_room():
    room_df = pd.read_csv(meta_path/"room.csv")

    return room_df

def read_meta_sensor():
    sensor_df = pd.read_csv(meta_path/"sensor.csv")

    return sensor_df
# survey_responses = read_survey_responses()
# print(survey_responses.head())