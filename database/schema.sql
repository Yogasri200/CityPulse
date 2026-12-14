-- ==========================================
-- CITYPULSE STAR SCHEMA
-- ==========================================

-- ==========================================
-- 1. DIM_LOCATION
-- ==========================================

CREATE TABLE IF NOT EXISTS Dim_Location (
    Location_ID VARCHAR(10) PRIMARY KEY,
    Sensor_ID VARCHAR(10),
    Street_Name VARCHAR(100),
    District VARCHAR(50),
    Latitude DECIMAL(10, 6),
    Longitude DECIMAL(10, 6),
    Road_Type VARCHAR(50),
    Speed_Limit_KMH DECIMAL(5, 2)
);


-- ==========================================
-- 2. DIM_TIME
-- ==========================================

CREATE TABLE IF NOT EXISTS Dim_Time (
    Time_ID INTEGER PRIMARY KEY,
    Time_Value TIME,
    Hour INTEGER,
    Minute INTEGER,
    Operational_Period VARCHAR(30)
);


-- ==========================================
-- 3. DIM_DATE
-- ==========================================

CREATE TABLE IF NOT EXISTS Dim_Date (
    Date_ID INTEGER PRIMARY KEY,
    Full_Date DATE,
    Day INTEGER,
    Day_Name VARCHAR(20),
    Month INTEGER,
    Month_Name VARCHAR(20),
    Quarter INTEGER,
    Is_Weekend BOOLEAN,
    Is_Public_Holiday BOOLEAN
);


-- ==========================================
-- 4. DIM_WEATHER
-- ==========================================

CREATE TABLE IF NOT EXISTS Dim_Weather (
    Weather_ID VARCHAR(10) PRIMARY KEY,
    Temperature_C DECIMAL(5, 2),
    Precipitation_Intensity VARCHAR(20),
    Precipitation_MM DECIMAL(6, 2),
    Visibility_KM DECIMAL(5, 2),
    Road_Surface VARCHAR(30)
);

-- ==========================================
-- 5. FACT_TRAFFIC_FLOW
-- ==========================================

CREATE TABLE IF NOT EXISTS Fact_Traffic_Flow (
    Traffic_ID BIGINT PRIMARY KEY,

    Location_ID VARCHAR(10),
    Date_ID INTEGER,
    Time_ID INTEGER,
    Weather_ID VARCHAR(10),

    Vehicle_Count INTEGER,
    Average_Speed_KMH DECIMAL(6, 2),
    Occupancy_Rate DECIMAL(6, 2),
    Congestion_Index DECIMAL(6, 2),

    FOREIGN KEY (Location_ID)
        REFERENCES Dim_Location(Location_ID),

    FOREIGN KEY (Date_ID)
        REFERENCES Dim_Date(Date_ID),

    FOREIGN KEY (Time_ID)
        REFERENCES Dim_Time(Time_ID),

    FOREIGN KEY (Weather_ID)
        REFERENCES Dim_Weather(Weather_ID)
);

-- ==========================================
-- 6. FACT_EMERGENCY_TRIP
-- ==========================================

CREATE TABLE IF NOT EXISTS Fact_Emergency_Trip (
    Trip_ID INTEGER PRIMARY KEY,

    Origin_Location_ID VARCHAR(10),
    Destination_Location_ID VARCHAR(10),

    Emergency_Type INTEGER,

    Expected_Duration_Mins DECIMAL(6, 2),
    Actual_Duration_Mins DECIMAL(6, 2),
    Delay_Mins DECIMAL(6, 2),

    FOREIGN KEY (Origin_Location_ID)
        REFERENCES Dim_Location(Location_ID),

    FOREIGN KEY (Destination_Location_ID)
        REFERENCES Dim_Location(Location_ID)
);

-- ==========================================
-- INDEXES
-- ==========================================

CREATE INDEX idx_traffic_location
ON Fact_Traffic_Flow(Location_ID);

CREATE INDEX idx_traffic_date
ON Fact_Traffic_Flow(Date_ID);

CREATE INDEX idx_traffic_time
ON Fact_Traffic_Flow(Time_ID);

CREATE INDEX idx_traffic_weather
ON Fact_Traffic_Flow(Weather_ID);

CREATE INDEX idx_emergency_origin
ON Fact_Emergency_Trip(Origin_Location_ID);

CREATE INDEX idx_emergency_destination
ON Fact_Emergency_Trip(Destination_Location_ID);

