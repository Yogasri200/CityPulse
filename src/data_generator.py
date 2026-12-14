import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta

# --------------------------------------------------
# CITYPULSE - SYNTHETIC DATA GENERATOR
# --------------------------------------------------

np.random.seed(42)

# Create output folder
OUTPUT_DIR = "data/raw"
os.makedirs(OUTPUT_DIR, exist_ok=True)

print("🚦 CityPulse Data Generator Started")
print("-----------------------------------")


# --------------------------------------------------
# 1. LOCATION DATA
# --------------------------------------------------

locations = [
    ["L001", "S001", "Anna Salai", "District 1", 13.0569, 80.2425, "Highway", 60],
    ["L002", "S002", "Mount Road", "District 1", 13.0600, 80.2500, "Main Road", 50],
    ["L003", "S003", "Guindy Junction", "District 2", 13.0067, 80.2206, "Highway", 60],
    ["L004", "S004", "T Nagar Junction", "District 2", 13.0418, 80.2341, "Main Road", 50],
    ["L005", "S005", "Adyar Bridge", "District 3", 13.0068, 80.2570, "Bridge", 40],
    ["L006", "S006", "Velachery Main Road", "District 3", 12.9815, 80.2180, "Main Road", 50],
    ["L007", "S007", "OMR Junction", "District 4", 12.9352, 80.2300, "Highway", 60],
    ["L008", "S008", "Sholinganallur", "District 4", 12.9010, 80.2279, "Highway", 60],
    ["L009", "S009", "Porur Junction", "District 5", 13.0380, 80.1565, "Main Road", 50],
    ["L010", "S010", "Tambaram Junction", "District 5", 12.9249, 80.1000, "Highway", 60],
    ["L011", "S011", "Marina Junction", "District 1", 13.0500, 80.2824, "Main Road", 40],
    ["L012", "S012", "Egmore Junction", "District 1", 13.0732, 80.2609, "Main Road", 50],
    ["L013", "S013", "Pallavaram Junction", "District 5", 12.9675, 80.1491, "Main Road", 50],
    ["L014", "S014", "Chrompet Junction", "District 5", 12.9516, 80.1462, "Main Road", 50],
    ["L015", "S015", "Madhya Kailash", "District 3", 13.0108, 80.2528, "Main Road", 50]
]

locations_df = pd.DataFrame(
    locations,
    columns=[
        "Location_ID",
        "Sensor_ID",
        "Street_Name",
        "District",
        "Latitude",
        "Longitude",
        "Road_Type",
        "Speed_Limit_KMH"
    ]
)

locations_df.to_csv(
    f"{OUTPUT_DIR}/locations.csv",
    index=False
)

print("✅ locations.csv created")


# --------------------------------------------------
# 2. TIME DIMENSION
# --------------------------------------------------

time_data = []

time_id = 1

for hour in range(24):
    for minute in [0, 15, 30, 45]:

        if 7 <= hour <= 9:
            period = "Morning Peak"
        elif 17 <= hour <= 20:
            period = "Evening Peak"
        elif 10 <= hour <= 16:
            period = "Off-Peak"
        else:
            period = "Night"

        time_data.append([
            time_id,
            f"{hour:02d}:{minute:02d}",
            hour,
            minute,
            period
        ])

        time_id += 1

time_df = pd.DataFrame(
    time_data,
    columns=[
        "Time_ID",
        "Time",
        "Hour",
        "Minute",
        "Operational_Period"
    ]
)

time_df.to_csv(
    f"{OUTPUT_DIR}/time.csv",
    index=False
)

print("✅ time.csv created")


# --------------------------------------------------
# 3. DATE DIMENSION
# --------------------------------------------------

date_data = []

start_date = datetime(2026, 1, 1)

for i in range(90):

    current_date = start_date + timedelta(days=i)

    date_data.append([
        int(current_date.strftime("%Y%m%d")),
        current_date.strftime("%Y-%m-%d"),
        current_date.day,
        current_date.strftime("%A"),
        current_date.month,
        current_date.strftime("%B"),
        (current_date.month - 1) // 3 + 1,
        current_date.weekday() >= 5,
        False
    ])

date_df = pd.DataFrame(
    date_data,
    columns=[
        "Date_ID",
        "Full_Date",
        "Day",
        "Day_Name",
        "Month",
        "Month_Name",
        "Quarter",
        "Is_Weekend",
        "Is_Public_Holiday"
    ]
)

date_df.to_csv(
    f"{OUTPUT_DIR}/dates.csv",
    index=False
)

print("✅ dates.csv created")


# --------------------------------------------------
# 4. WEATHER DIMENSION
# --------------------------------------------------

weather_conditions = [
    ["W001", 29.5, "None", 0.0, 10.0, "Dry"],
    ["W002", 28.2, "Light", 2.5, 8.0, "Wet"],
    ["W003", 26.7, "Moderate", 8.0, 5.0, "Wet"],
    ["W004", 25.1, "Heavy", 18.0, 2.0, "Very Wet"],
    ["W005", 30.1, "None", 0.0, 10.0, "Dry"]
]

weather_df = pd.DataFrame(
    weather_conditions,
    columns=[
        "Weather_ID",
        "Temperature_C",
        "Precipitation_Intensity",
        "Precipitation_MM",
        "Visibility_KM",
        "Road_Surface"
    ]
)

weather_df.to_csv(
    f"{OUTPUT_DIR}/weather.csv",
    index=False
)

print("✅ weather.csv created")


# --------------------------------------------------
# 5. TRAFFIC FLOW FACT DATA
# --------------------------------------------------

traffic_data = []

traffic_id = 1

# Generate 90 days × 24 hours × 4 intervals × 15 locations
for date_index in range(90):

    current_date = start_date + timedelta(days=date_index)

    for hour in range(24):

        for minute in [0, 15, 30, 45]:

            # Determine traffic intensity
            if 7 <= hour <= 9:
                base_traffic = 1.5
            elif 17 <= hour <= 20:
                base_traffic = 1.7
            elif 10 <= hour <= 16:
                base_traffic = 1.0
            else:
                base_traffic = 0.4

            for location in locations:

                location_id = location[0]

                # Some locations intentionally have higher congestion
                if location_id in ["L003", "L004", "L007", "L008"]:
                    hotspot_factor = 1.5
                else:
                    hotspot_factor = 1.0

                vehicle_count = int(
                    np.random.normal(
                        150 * base_traffic * hotspot_factor,
                        25
                    )
                )

                vehicle_count = max(vehicle_count, 5)

                speed = np.random.normal(
                    48 / base_traffic / hotspot_factor,
                    5
                )

                speed = max(min(speed, 60), 5)

                occupancy = (
                    vehicle_count / 300
                ) * 100

                occupancy += np.random.normal(0, 5)

                occupancy = max(min(occupancy, 100), 1)

                # Congestion calculation
                congestion = (
                    (1 - speed / location[7]) * 100
                )

                congestion = (
                    congestion * 0.6
                    + occupancy * 0.4
                )

                congestion = max(
                    min(congestion, 100),
                    0
                )

                traffic_data.append([
                    traffic_id,
                    location_id,
                    int(current_date.strftime("%Y%m%d")),
                    ((hour * 4) + minute // 15) + 1,
                    np.random.choice(
                        ["W001", "W002", "W003", "W004", "W005"],
                        p=[0.45, 0.20, 0.12, 0.08, 0.15]
                    ),
                    vehicle_count,
                    round(speed, 2),
                    round(occupancy, 2),
                    round(congestion, 2)
                ])

                traffic_id += 1


traffic_df = pd.DataFrame(
    traffic_data,
    columns=[
        "Traffic_ID",
        "Location_ID",
        "Date_ID",
        "Time_ID",
        "Weather_ID",
        "Vehicle_Count",
        "Average_Speed_KMH",
        "Occupancy_Rate",
        "Congestion_Index"
    ]
)

traffic_df.to_csv(
    f"{OUTPUT_DIR}/traffic_flow.csv",
    index=False
)

print("✅ traffic_flow.csv created")


# --------------------------------------------------
# 6. EMERGENCY TRIPS
# --------------------------------------------------

emergency_data = []

for trip_id in range(1, 501):

    origin = np.random.choice(locations_df["Location_ID"])
    destination = np.random.choice(locations_df["Location_ID"])

    while destination == origin:
        destination = np.random.choice(
            locations_df["Location_ID"]
        )

    expected_duration = np.random.randint(5, 25)

    delay = np.random.randint(0, 15)

    actual_duration = expected_duration + delay

    emergency_data.append([
        trip_id,
        origin,
        destination,
        np.random.randint(1, 4),
        expected_duration,
        actual_duration,
        delay
    ])

emergency_df = pd.DataFrame(
    emergency_data,
    columns=[
        "Trip_ID",
        "Origin_Location_ID",
        "Destination_Location_ID",
        "Emergency_Type",
        "Expected_Duration_Mins",
        "Actual_Duration_Mins",
        "Delay_Mins"
    ]
)

emergency_df.to_csv(
    f"{OUTPUT_DIR}/emergency_trips.csv",
    index=False
)

print("✅ emergency_trips.csv created")

print("-----------------------------------")
print("🎉 CityPulse dataset generation completed!")
print()
print("Files created inside data/raw/")
print("1. locations.csv")
print("2. time.csv")
print("3. dates.csv")
print("4. weather.csv")
print("5. traffic_flow.csv")
print("6. emergency_trips.csv")