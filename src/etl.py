import pandas as pd
import psycopg2

# ==========================================
# CITYPULSE ETL PIPELINE
# CSV → PostgreSQL
# ==========================================

DB_CONFIG = {
    "host": "localhost",
    "port": "5432",
    "database": "citypulse",
    "user": "postgres",
    "password": "suba2006"
}

DATA_DIR = "data/raw"


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_connection():

    return psycopg2.connect(
        host=DB_CONFIG["host"],
        port=DB_CONFIG["port"],
        database=DB_CONFIG["database"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"]
    )


# ==========================================
# LOAD LOCATIONS
# ==========================================

def load_locations(cursor):

    df = pd.read_csv(
        f"{DATA_DIR}/locations.csv"
    )

    for _, row in df.iterrows():

        cursor.execute(
            """
            INSERT INTO Dim_Location
            (
                Location_ID,
                Sensor_ID,
                Street_Name,
                District,
                Latitude,
                Longitude,
                Road_Type,
                Speed_Limit_KMH
            )
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT (Location_ID) DO NOTHING
            """,
            tuple(row)
        )

    print(f"✅ Locations loaded: {len(df)}")


# ==========================================
# LOAD TIME
# ==========================================

def load_time(cursor):

    df = pd.read_csv(
        f"{DATA_DIR}/time.csv"
    )

    for _, row in df.iterrows():

        cursor.execute(
            """
            INSERT INTO Dim_Time
            (
                Time_ID,
                Time_Value,
                Hour,
                Minute,
                Operational_Period
            )
            VALUES (%s,%s,%s,%s,%s)
            ON CONFLICT (Time_ID) DO NOTHING
            """,
            (
                int(row["Time_ID"]),
                row["Time"],
                int(row["Hour"]),
                int(row["Minute"]),
                row["Operational_Period"]
            )
        )

    print(f"✅ Time records loaded: {len(df)}")


# ==========================================
# LOAD DATES
# ==========================================

def load_dates(cursor):

    df = pd.read_csv(
        f"{DATA_DIR}/dates.csv"
    )

    for _, row in df.iterrows():

        cursor.execute(
            """
            INSERT INTO Dim_Date
            (
                Date_ID,
                Full_Date,
                Day,
                Day_Name,
                Month,
                Month_Name,
                Quarter,
                Is_Weekend,
                Is_Public_Holiday
            )
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT (Date_ID) DO NOTHING
            """,
            (
                int(row["Date_ID"]),
                row["Full_Date"],
                int(row["Day"]),
                row["Day_Name"],
                int(row["Month"]),
                row["Month_Name"],
                int(row["Quarter"]),
                bool(row["Is_Weekend"]),
                bool(row["Is_Public_Holiday"])
            )
        )

    print(f"✅ Date records loaded: {len(df)}")


# ==========================================
# LOAD WEATHER
# ==========================================

def load_weather(cursor):

    df = pd.read_csv(
        f"{DATA_DIR}/weather.csv",
        keep_default_na=False
    )

    for _, row in df.iterrows():

        cursor.execute(
            """
            INSERT INTO Dim_Weather
            (
                Weather_ID,
                Temperature_C,
                Precipitation_Intensity,
                Precipitation_MM,
                Visibility_KM,
                Road_Surface
            )
            VALUES (%s,%s,%s,%s,%s,%s)
            ON CONFLICT (Weather_ID) DO NOTHING
            """,
            (
                row["Weather_ID"],
                float(row["Temperature_C"]),
                row["Precipitation_Intensity"],
                float(row["Precipitation_MM"]),
                float(row["Visibility_KM"]),
                row["Road_Surface"]
            )
        )

    print(f"✅ Weather records loaded: {len(df)}")


# ==========================================
# LOAD TRAFFIC FACT
# ==========================================

def load_traffic(cursor):

    df = pd.read_csv(
        f"{DATA_DIR}/traffic_flow.csv"
    )

    for _, row in df.iterrows():

        cursor.execute(
            """
            INSERT INTO Fact_Traffic_Flow
            (
                Traffic_ID,
                Location_ID,
                Date_ID,
                Time_ID,
                Weather_ID,
                Vehicle_Count,
                Average_Speed_KMH,
                Occupancy_Rate,
                Congestion_Index
            )
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT (Traffic_ID) DO NOTHING
            """,
            (
                int(row["Traffic_ID"]),
                row["Location_ID"],
                int(row["Date_ID"]),
                int(row["Time_ID"]),
                row["Weather_ID"],
                int(row["Vehicle_Count"]),
                float(row["Average_Speed_KMH"]),
                float(row["Occupancy_Rate"]),
                float(row["Congestion_Index"])
            )
        )

    print(f"✅ Traffic records loaded: {len(df)}")


# ==========================================
# LOAD EMERGENCY TRIPS
# ==========================================

def load_emergency(cursor):

    df = pd.read_csv(
        f"{DATA_DIR}/emergency_trips.csv"
    )

    for _, row in df.iterrows():

        cursor.execute(
            """
            INSERT INTO Fact_Emergency_Trip
            (
                Trip_ID,
                Origin_Location_ID,
                Destination_Location_ID,
                Emergency_Type,
                Expected_Duration_Mins,
                Actual_Duration_Mins,
                Delay_Mins
            )
            VALUES (%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT (Trip_ID) DO NOTHING
            """,
            (
                int(row["Trip_ID"]),
                row["Origin_Location_ID"],
                row["Destination_Location_ID"],
                int(row["Emergency_Type"]),
                float(row["Expected_Duration_Mins"]),
                float(row["Actual_Duration_Mins"]),
                float(row["Delay_Mins"])
            )
        )

    print(f"✅ Emergency records loaded: {len(df)}")


# ==========================================
# MAIN ETL PROCESS
# ==========================================

def main():

    print("🚦 CITYPULSE ETL PIPELINE")
    print("=" * 40)

    connection = None

    try:

        connection = get_connection()

        cursor = connection.cursor()

        print("✅ Connected to PostgreSQL")
        print()

        # Dimensions first
        load_locations(cursor)
        load_time(cursor)
        load_dates(cursor)
        load_weather(cursor)

        # Facts after dimensions
        load_traffic(cursor)
        load_emergency(cursor)

        connection.commit()

        cursor.close()

        print()
        print("=" * 40)
        print("🎉 ETL PROCESS COMPLETED SUCCESSFULLY!")
        print("=" * 40)

    except Exception as e:

        if connection:
            connection.rollback()

        print("❌ ETL FAILED")
        print("Error:", e)

    finally:

        if connection:
            connection.close()


if __name__ == "__main__":
    main()