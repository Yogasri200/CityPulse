import pandas as pd
import networkx as nx
import psycopg2

# ==========================================
# CITYPULSE - EMERGENCY ROUTE OPTIMIZER
# ==========================================

DB_CONFIG = {
    "host": "localhost",
    "port": "5432",
    "database": "citypulse",
    "user": "postgres",
    "password": "suba2006"
}

print("🚑 CITYPULSE EMERGENCY ROUTE OPTIMIZER")
print("=" * 50)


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
# 2. LOAD LOCATION DATA
# ==========================================

location_query = """
SELECT
    location_id,
    street_name,
    latitude,
    longitude,
    speed_limit_kmh
FROM dim_location
ORDER BY location_id;
"""

locations = pd.read_sql(
    location_query,
    connection
)

print(f"✅ Loaded {len(locations)} locations")


# ==========================================
# 3. LOAD TRAFFIC DATA
# ==========================================

traffic_query = """
SELECT
    location_id,
    AVG(congestion_index) AS average_congestion,
    AVG(average_speed_kmh) AS average_speed
FROM fact_traffic_flow
GROUP BY location_id;
"""

traffic = pd.read_sql(
    traffic_query,
    connection
)

print(
    f"✅ Loaded traffic information for "
    f"{len(traffic)} locations"
)


connection.close()


# ==========================================
# 4. MERGE LOCATION + TRAFFIC DATA
# ==========================================

df = locations.merge(
    traffic,
    on="location_id",
    how="left"
)

print("✅ Location and traffic data merged")


# ==========================================
# 5. CREATE ROAD GRAPH
# ==========================================

G = nx.Graph()

for _, row in df.iterrows():

    G.add_node(
        row["location_id"],
        street=row["street_name"],
        latitude=row["latitude"],
        longitude=row["longitude"]
    )


# ==========================================
# 6. CREATE ROAD CONNECTIONS
# ==========================================

location_ids = df["location_id"].tolist()

for i in range(len(location_ids) - 1):

    source = location_ids[i]
    target = location_ids[i + 1]

    source_data = df[
        df["location_id"] == source
    ].iloc[0]

    target_data = df[
        df["location_id"] == target
    ].iloc[0]


    # --------------------------------------
    # Average speed of the road
    # --------------------------------------

    average_speed = (
        source_data["average_speed"] +
        target_data["average_speed"]
    ) / 2


    # --------------------------------------
    # Geographic distance
    # --------------------------------------

    distance = (
        (
            (source_data["latitude"] -
             target_data["latitude"]) ** 2
            +
            (source_data["longitude"] -
             target_data["longitude"]) ** 2
        ) ** 0.5
    )


    # --------------------------------------
    # Avoid division by zero
    # --------------------------------------

    if average_speed <= 0:
        average_speed = 1


    # --------------------------------------
    # Basic travel time
    # --------------------------------------

    travel_time = (
        distance / average_speed
    ) * 60


    # --------------------------------------
    # Dynamic congestion
    # --------------------------------------

    average_congestion = (
        source_data["average_congestion"] +
        target_data["average_congestion"]
    ) / 2


    # --------------------------------------
    # Congestion multiplier
    # --------------------------------------

    congestion_multiplier = (
        1 + (average_congestion / 100)
    )


    # --------------------------------------
    # Dynamic route weight
    # --------------------------------------

    dynamic_weight = (
        travel_time *
        congestion_multiplier
    )


    # --------------------------------------
    # Add road to graph
    # --------------------------------------

    G.add_edge(
        source,
        target,
        weight=dynamic_weight,
        travel_time=travel_time,
        congestion=average_congestion
    )


print("✅ Road network created")
print(f"📍 Nodes: {G.number_of_nodes()}")
print(f"🛣️ Roads: {G.number_of_edges()}")


# ==========================================
# 7. DIJKSTRA ROUTE
# ==========================================

origin = location_ids[0]
destination = location_ids[-1]

print()
print("🚑 Emergency Trip")
print("-" * 50)

print(f"Origin      : {origin}")
print(f"Destination : {destination}")


try:

    # --------------------------------------
    # Find optimized route
    # --------------------------------------

    route = nx.dijkstra_path(
        G,
        origin,
        destination,
        weight="weight"
    )


    # --------------------------------------
    # Calculate total route cost
    # --------------------------------------

    route_distance = nx.dijkstra_path_length(
        G,
        origin,
        destination,
        weight="weight"
    )


    print()
    print("🚨 OPTIMIZED ROUTE")
    print("-" * 50)

    print(" → ".join(route))


    # ======================================
    # 8. ROUTE DETAILS
    # ======================================

    print()
    print("🛣️ ROUTE DETAILS")
    print("-" * 50)

    for i in range(len(route) - 1):

        source_node = route[i]
        target_node = route[i + 1]

        edge_data = G[
            source_node
        ][
            target_node
        ]


        print(
            f"{source_node} → {target_node} | "
            f"Congestion: "
            f"{edge_data['congestion']:.2f}% | "
            f"Travel Time: "
            f"{edge_data['travel_time']:.2f} mins"
        )


    # ======================================
    # 9. TOTAL TIME
    # ======================================

    print()

    print(
        f"⏱️ Estimated dynamic travel cost: "
        f"{route_distance:.2f} minutes"
    )


except nx.NetworkXNoPath:

    print("❌ No route found")


# ==========================================
# 10. COMPLETION
# ==========================================

print()
print("=" * 50)
print("🎉 ROUTE OPTIMIZATION COMPLETED!")