import pandas as pd
import psycopg2
import folium
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler


# ==========================================
# CITYPULSE - DBSCAN HOTSPOT DETECTION
# ==========================================

DB_CONFIG = {
    "host": "localhost",
    "port": "5432",
    "database": "citypulse",
    "user": "postgres",
    "password": "suba2006"
}


print("🔥 CITYPULSE DBSCAN HOTSPOT DETECTION")
print("=" * 45)


# ==========================================
# 1. CONNECT TO POSTGRESQL
# ==========================================

connection = psycopg2.connect(
    host=DB_CONFIG["host"],
    port=DB_CONFIG["port"],
    database=DB_CONFIG["database"],
    user=DB_CONFIG["user"],
    password=DB_CONFIG["password"]
)

print("✅ PostgreSQL connected")


# ==========================================
# 2. GET LOCATION + TRAFFIC DATA
# ==========================================

query = """
SELECT
    l.Location_ID,
    l.Street_Name,
    l.District,
    l.Latitude,
    l.Longitude,
    AVG(f.Congestion_Index) AS Average_Congestion

FROM Fact_Traffic_Flow f

JOIN Dim_Location l
    ON f.Location_ID = l.Location_ID

GROUP BY
    l.Location_ID,
    l.Street_Name,
    l.District,
    l.Latitude,
    l.Longitude

ORDER BY Average_Congestion DESC;
"""


df = pd.read_sql(query, connection)

connection.close()

print(f"✅ Retrieved {len(df)} locations")


# ==========================================
# 3. DISPLAY CONGESTION DATA
# ==========================================

print("\n📊 LOCATION CONGESTION")
print("-" * 45)

print(df.to_string(index=False))


# ==========================================
# 4. PREPARE DATA FOR DBSCAN
# ==========================================

coordinates = df[
    [
        "latitude",
        "longitude"
    ]
].values

scaled_coordinates = StandardScaler().fit_transform(
    coordinates
)


# ==========================================
# 5. APPLY DBSCAN
# ==========================================

dbscan = DBSCAN(
    eps=0.7,
    min_samples=2
)

df["cluster"] = dbscan.fit_predict(
    scaled_coordinates
)


# ==========================================
# 6. IDENTIFY HOTSPOTS
# ==========================================

hotspots = df[
    df["average_congestion"] >= 50
].copy()

print("\n🔥 TRAFFIC HOTSPOTS")
print("-" * 45)

print(
    hotspots[
        [
            "location_id",
            "street_name",
            "district",
            "average_congestion",
            "cluster"
        ]
    ].to_string(index=False)
)


# ==========================================
# 7. CLUSTER SUMMARY
# ==========================================

print("\n🔥 DBSCAN CLUSTER SUMMARY")
print("-" * 45)

cluster_summary = (
    df[df["cluster"] != -1]
    .groupby("cluster")
    .agg(
        Locations=("location_id", "count"),
        Average_Congestion=("average_congestion", "mean")
    )
    .reset_index()
)

print(
    cluster_summary.to_string(index=False)
)


# ==========================================
# 8. SAVE RESULTS
# ==========================================

output_file = "data/processed/dbscan_hotspots.csv"
hotspots.to_csv(
    output_file,
    index=False
)

print("\n✅ Hotspot results saved to:")
print(output_file)

print("\n🎉 DBSCAN HOTSPOT DETECTION COMPLETED!")
# ==========================================
# 9. CREATE INTERACTIVE HOTSPOT MAP
# ==========================================

print("\n🗺️ Creating hotspot map...")

city_map = folium.Map(
    location=[13.02, 80.22],
    zoom_start=11
)

for _, row in hotspots.iterrows():

    popup_text = f"""
    <b>Street:</b> {row['street_name']}<br>
    <b>District:</b> {row['district']}<br>
    <b>Congestion:</b> {row['average_congestion']:.2f}<br>
    <b>DBSCAN Cluster:</b> {row['cluster']}
    """

    folium.CircleMarker(
        location=[
            row["latitude"],
            row["longitude"]
        ],
        radius=8,
        popup=popup_text,
        tooltip=row["street_name"],
        fill=True
    ).add_to(city_map)


# Save map
map_file = "maps/citypulse_hotspot_map.html"

city_map.save(map_file)

print(f"✅ Hotspot map saved to: {map_file}")
print("🎉 MAP GENERATION COMPLETED!")