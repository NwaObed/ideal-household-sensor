import pandas as pd
from pathlib import Path

from extraction.extract_csvs import read_survey_responses, read_meta_home, read_meta_person, read_meta_sensor, read_meta_room


BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DATA_DIR = BASE_DIR / "Data"

home_df = read_meta_home()
person_df = read_meta_person()
room_df = read_meta_room()
sensor_df = read_meta_sensor()
survey_responses = read_survey_responses()


#Feature engineering

#Home
home_features = ["homeid",
                 "install_type",
                 "hometype",
                 "occupancy",
                 "build_era",
                 "new_build_year",
                 "outdoor_space",
                 "outdoor_drying"]

room_features = ["roomid",
                 "homeid",
                 "type",
                 "externalwindows",
                 "externaldoors",
                 "externalwalls",
                 "floorarea",
                 "height",
                 "radiators",
                 "trvs",
                 "clothesdrying",
                 "windowsopen",
                 "thermostat"]

person_features = ["personid",
                   "homeid",
                   "primaryparticipant",
                   "gender"]

survey_features = ["personid",
                   "homeid",
                   "primary_facetoface_initial",
                   "all_inapp_initial",
                   "primary_web_mid",
                   "all_inapp_mid",
                   "all_web_end",
                   "damp_probs_1d_end"]

home_df = home_df[home_features]
room_df = room_df[room_features]
person_df = person_df[person_features]
survey_responses = survey_responses[survey_features]


df = pd.merge(home_df, room_df, on="homeid", how="inner") # gives us the rooms and their corresponding homes


df = pd.merge(df, person_df, on="homeid", how="inner") # gives us the rooms and their corresponding homes and the people in those homes/rooms

df = pd.merge(df, survey_responses, on="personid", how="inner") # gives us the rooms and their corresponding homes and the people in those homes/rooms and their survey responses

df.drop("homeid_y", axis=1, inplace=True) # drop the duplicate homeid column

df.rename(columns={"homeid_x": "homeid"}, inplace=True) # rename the homeid_x column to homeid

sensor_df.rename(columns={"type": "sensor_type"}, inplace=True)

# Due to disagreement, limit the study to primary participants only

df = df[df.primaryparticipant == 1]

# Select only respondents with damp entries
df = df[df["damp_probs_1d_end"].notna()]

# remove respondents that are neutral to reporting damp risk
df = df[df["damp_probs_1d_end"] != 4]

#Merge the sensor_df to the sensor readings in a room.
df = pd.merge(df, sensor_df, on="roomid", how="inner")

# Select sensors types
df = df[df.sensor_type.isin (['light', 'humidity', 'temperature'])]

df.to_csv(OUTPUT_DATA_DIR/"output_meta_data/cleaned_sensor_data.csv", index=False)

print(df.head())