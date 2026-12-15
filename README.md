# 🏙️ CityPulse

**Smart Urban Mobility & Emergency Logistics Analytics Platform**

CityPulse is a data warehousing and data mining project for urban traffic. It generates synthetic sensor data for 15 Chennai locations, loads it into a PostgreSQL star schema, detects congestion hotspots with **DBSCAN**, finds traffic-aware emergency routes with **Dijkstra's algorithm**, and presents everything in a **Streamlit** dashboard with interactive **Folium** maps.

## Features

- **Synthetic data generator** – 90 days × 96 fifteen-minute intervals × 15 locations (129,600 traffic readings) plus 500 emergency trips
- **Star-schema warehouse** – 4 dimensions (location, time, date, weather) and 2 fact tables (traffic flow, emergency trips) in PostgreSQL
- **ETL pipeline** – CSV → PostgreSQL with idempotent inserts (`ON CONFLICT DO NOTHING`)
- **Data quality check** – row, column and missing-value report for every raw file
- **Hotspot detection** – DBSCAN clustering on location coordinates, filtered by average congestion
- **Emergency route optimizer** – congestion-weighted shortest path using NetworkX
- **Dashboard** – KPIs, congestion table and chart, route calculator and hotspot map

## Tech Stack

Python 3.13 · PostgreSQL · pandas / NumPy · scikit-learn (DBSCAN) · NetworkX (Dijkstra) · Folium · Streamlit · psycopg2

## Project Structure

```
CityPulse/
├── dashboard/
│   └── app.py                  # Streamlit dashboard
├── data/
│   ├── raw/                    # Generated CSVs (dimensions + facts)
│   └── processed/              # DBSCAN hotspot output
├── database/
│   ├── schema.sql              # Star schema + indexes
│   └── queries.sql             # Sample OLAP queries
├── maps/
│   └── citypulse_hotspot_map.html
├── src/
│   ├── data_generator.py       # Synthetic data
│   ├── data_check.py           # Data quality report
│   ├── etl.py                  # CSV → PostgreSQL
│   ├── dbscan_hotspots.py      # Hotspot detection + map
│   ├── route_optimizer.py      # Dijkstra emergency routing
│   └── database.py             # (placeholder)
├── test_database.py            # PostgreSQL connection test
├── requirements.txt
└── README.md
```

## Data Warehouse Design

| Table | Type | Description |
|---|---|---|
| `Dim_Location` | Dimension | Sensor, street, district, coordinates, road type, speed limit |
| `Dim_Time` | Dimension | 96 intervals per day with operational period (Morning Peak, Evening Peak, Off-Peak, Night) |
| `Dim_Date` | Dimension | 90 days from 2026-01-01 with weekday, month, quarter, weekend flag |
| `Dim_Weather` | Dimension | 5 weather conditions (temperature, precipitation, visibility, road surface) |
| `Fact_Traffic_Flow` | Fact | Vehicle count, average speed, occupancy rate, congestion index |
| `Fact_Emergency_Trip` | Fact | Origin, destination, expected vs actual duration, delay |

## Getting Started

### Prerequisites

- Python 3.10+
- PostgreSQL 14+ running on `localhost:5432`

### 1. Install dependencies

```bash
python -m venv venv
venv\Scripts\activate            # Windows
# source venv/bin/activate       # macOS / Linux

pip install pandas numpy psycopg2-binary scikit-learn networkx folium streamlit streamlit-folium
```

### 2. Create the database

```bash
psql -U postgres -c "CREATE DATABASE citypulse;"
psql -U postgres -d citypulse -f database/schema.sql
```

### 3. Configure credentials

The scripts define `DB_CONFIG` at the top of `src/etl.py`, `src/dbscan_hotspots.py`, `src/route_optimizer.py`, `dashboard/app.py` and `test_database.py`. Set your own PostgreSQL password there (or move it to an environment variable / `.env` file). **Never commit real passwords.**

### 4. Run the pipeline

Run every command from the project root.

```bash
python src/data_generator.py        # 1. generate data/raw/*.csv
python src/data_check.py            # 2. verify data quality
python test_database.py             # 3. confirm DB connection
python src/etl.py                   # 4. load warehouse
python src/dbscan_hotspots.py       # 5. hotspots + map
python src/route_optimizer.py       # 6. sample emergency route
streamlit run dashboard/app.py      # 7. launch dashboard
```

## How It Works

**Congestion index** – `0.6 × (1 − speed / speed_limit) × 100 + 0.4 × occupancy`, clipped to 0–100.

**Hotspot detection** – average congestion is computed per location, coordinates are standardised, and DBSCAN (`eps=0.7`, `min_samples=2`) groups nearby locations. Locations with average congestion ≥ 50 are exported as hotspots.

**Route optimisation** – each location is a graph node. Edge weight = `travel_time × (1 + avg_congestion / 100)`. Dijkstra returns the lowest-cost path between the chosen origin and destination.

## Known Limitations

- Road connections are created between consecutive `Location_ID`s, not real road topology.
- Edge distance is measured in degrees, so the route "minutes" are a relative cost, not real travel time. Convert to km (e.g. haversine) for realistic ETAs.
- With the default generator settings no location reaches a congestion of 50, so the hotspot CSV is empty. Lower the threshold in `dbscan_hotspots.py` (e.g. to 40) to see hotspots.
- `requirements.txt` was empty in the uploaded project; the install line above lists what the code imports.

## Author

Built as a Data Warehousing & Data Mining project.

## Project Output

> These results were reproduced with the project's own logic on the included `data/raw` CSVs (seed 42). Your PostgreSQL run should match.

### Data volume

| File | Rows |
|---|---|
| locations.csv | 15 |
| time.csv | 96 |
| dates.csv | 90 |
| weather.csv | 5 |
| traffic_flow.csv | 129,600 |
| emergency_trips.csv | 500 |

### Dashboard KPIs

| 📍 Locations | 🚦 Traffic Records | 📊 Avg Congestion | 🚑 Emergency Trips |
|---|---|---|---|
| 15 | 129,600 | 28.65 | 500 |

### Congestion by location (top 5)

| Location | Street | District | Avg Congestion | Avg Speed (km/h) |
|---|---|---|---|---|
| L008 | Sholinganallur | District 4 | 45.33 | 40.07 |
| L003 | Guindy Junction | District 2 | 45.29 | 40.10 |
| L007 | OMR Junction | District 4 | 45.19 | 40.19 |
| L004 | T Nagar Junction | District 2 | 37.91 | 40.07 |
| L001 | Anna Salai | District 1 | 30.96 | 47.61 |

The lowest are Adyar Bridge (16.36) and Marina Junction (16.35). The four deliberately congested generator locations (L003, L004, L007, L008) are the four worst.

### Congestion by operational period

| Period | Avg Congestion |
|---|---|
| Evening Peak | 64.93 |
| Morning Peak | 58.06 |
| Off-Peak | 30.93 |
| Night | 3.71 |

### DBSCAN clusters (`eps=0.7`, `min_samples=2`)

| Cluster | Locations | Avg Congestion |
|---|---|---|
| 0 | 2 (L007, L008 – OMR corridor) | 45.26 |
| 1 | 9 | 26.58 |
| 2 | 2 (L013, L014 – Pallavaram/Chrompet) | 23.09 |
| −1 (noise) | 2 (L009 Porur, L010 Tambaram) | – |

Hotspots with congestion ≥ 50: **0** (the highest is 45.33), so `data/processed/dbscan_hotspots.csv` contains only its header row.

### Emergency route (L001 → L015)

```
L001 → L002 → L003 → L004 → L005 → L006 → L007 → L008 → L009 → L010 → L011 → L012 → L013 → L014 → L015
```

15 stops. The busiest segment is L007 → L008 (45.26% congestion). The cost shown is about 1.84 in the script's relative units (see Known Limitations).

### Emergency trip statistics

| Metric | Mean |
|---|---|
| Expected duration | 14.61 min |
| Actual duration | 21.79 min |
| Delay | 7.18 min |

Trips are spread evenly across the three emergency types (158 / 166 / 176).

### Screens

> Captured from the running Streamlit app (`http://localhost:8501`).

**Dashboard – KPIs and congestion by location**

![Dashboard KPIs](docs/Screenshot_2026-12-14_21_42_42.png)

**Congestion analysis and highest-congestion locations**

![Congestion analysis](docs/Screenshot_2026-12-14_21_42_57.png)

**Emergency route optimizer (L001 → L015)**

![Route](docs/Screenshot_2026-12-14_21_43_32.png)

**Traffic hotspot map**

![Hotspot map](docs/Screenshot_2026-12-14_21_43_41.png)
