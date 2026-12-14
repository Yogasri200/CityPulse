import streamlit as st
import pandas as pd
import psycopg2
import networkx as nx
from streamlit_folium import st_folium
import folium


# ==========================================
# CITYPULSE DASHBOARD
# ==========================================

st.set_page_config(
    page_title="CityPulse",
    page_icon="🏙️",
    layout="wide"
)


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

DB_CONFIG = {
    "host": "localhost",
    "port": "5432",
    "database": "citypulse",
    "user": "postgres",
    "password": "suba2006"
}


# ==========================================
# PAGE TITLE
# ==========================================

st.title("🏙️ CityPulse")
st.subheader(
    "Smart Urban Mobility & Emergency Logistics Analytics Platform"
)

st.divider()


# ==========================================
# DATABASE CONNECTION
# ==========================================

@st.cache_resource
def get_connection():

    return psycopg2.connect(
        host=DB_CONFIG["host"],
        port=DB_CONFIG["port"],
        database=DB_CONFIG["database"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"]
    )


try:

    connection = get_connection()

    st.success("🟢 PostgreSQL Connected")

except Exception as e:

    st.error("🔴 Database connection failed")

    st.stop()


# ==========================================
# LOAD KPI DATA
# ==========================================

location_query = """
SELECT COUNT(*) AS total_locations
FROM dim_location;
"""

traffic_query = """
SELECT
    COUNT(*) AS total_records,
    AVG(congestion_index) AS average_congestion
FROM fact_traffic_flow;
"""

emergency_query = """
SELECT COUNT(*) AS total_trips
FROM fact_emergency_trip;
"""


locations = pd.read_sql(
    location_query,
    connection
)

traffic = pd.read_sql(
    traffic_query,
    connection
)

emergency = pd.read_sql(
    emergency_query,
    connection
)


# ==========================================
# KPI VALUES
# ==========================================

total_locations = int(
    locations["total_locations"].iloc[0]
)

total_records = int(
    traffic["total_records"].iloc[0]
)

average_congestion = float(
    traffic["average_congestion"].iloc[0]
)

total_trips = int(
    emergency["total_trips"].iloc[0]
)


# ==========================================
# KPI CARDS
# ==========================================

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(
        "📍 Locations",
        total_locations
    )

with col2:

    st.metric(
        "🚦 Traffic Records",
        f"{total_records:,}"
    )

with col3:

    st.metric(
        "📊 Avg Congestion",
        f"{average_congestion:.2f}"
    )

with col4:

    st.metric(
        "🚑 Emergency Trips",
        total_trips
    )


st.divider()


# ==========================================
# LOCATION CONGESTION
# ==========================================

st.header("🚦 Traffic Congestion by Location")

congestion_query = """
SELECT
    l.location_id,
    l.street_name,
    l.district,
    AVG(t.congestion_index) AS average_congestion
FROM fact_traffic_flow t
JOIN dim_location l
    ON t.location_id = l.location_id
GROUP BY
    l.location_id,
    l.street_name,
    l.district
ORDER BY average_congestion DESC;
"""

congestion_df = pd.read_sql(
    congestion_query,
    connection
)


# ==========================================
# DISPLAY TABLE
# ==========================================

st.dataframe(
    congestion_df,
    use_container_width=True
)


# ==========================================
# CONGESTION CHART
# ==========================================

st.header("📈 Congestion Analysis")

chart_data = congestion_df[
    [
        "street_name",
        "average_congestion"
    ]
].set_index("street_name")

st.bar_chart(chart_data)


# ==========================================
# TOP CONGESTED LOCATIONS
# ==========================================

st.header("🔥 Highest Congestion Locations")

top_locations = congestion_df.head(5)

for _, row in top_locations.iterrows():

    st.write(
        f"🔥 **{row['street_name']}** "
        f"({row['district']}) — "
        f"Congestion: "
        f"**{row['average_congestion']:.2f}**"
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "CityPulse | Data Warehousing + Data Mining "
    "| DBSCAN + Dijkstra"
)
# ==========================================
# EMERGENCY ROUTE OPTIMIZATION
# ==========================================

st.divider()

st.header("🚑 Emergency Route Optimization")

st.write(
    "Select an origin and destination to calculate "
    "the fastest traffic-aware emergency route."
)


# ==========================================
# GET LOCATION INFORMATION
# ==========================================

route_locations_query = """
SELECT
    location_id,
    street_name,
    district,
    latitude,
    longitude,
    speed_limit_kmh
FROM dim_location
ORDER BY location_id;
"""

route_locations = pd.read_sql(
    route_locations_query,
    connection
)


# Create readable location names
route_locations["display_name"] = (
    route_locations["location_id"]
    + " - "
    + route_locations["street_name"]
    + " ("
    + route_locations["district"]
    + ")"
)


# ==========================================
# ORIGIN AND DESTINATION
# ==========================================

col1, col2 = st.columns(2)

with col1:

    origin_name = st.selectbox(
        "📍 Select Origin",
        route_locations["display_name"],
        key="origin_location"
    )


with col2:

    destination_name = st.selectbox(
        "🏁 Select Destination",
        route_locations["display_name"],
        index=len(route_locations) - 1,
        key="destination_location"
    )


# Extract location IDs
origin_id = origin_name.split(" - ")[0]
destination_id = destination_name.split(" - ")[0]


# ==========================================
# SESSION STATE
# ==========================================

if "best_route" not in st.session_state:
    st.session_state.best_route = None

if "route_cost" not in st.session_state:
    st.session_state.route_cost = None

if "route_details" not in st.session_state:
    st.session_state.route_details = None

if "route_origin" not in st.session_state:
    st.session_state.route_origin = None

if "route_destination" not in st.session_state:
    st.session_state.route_destination = None


# ==========================================
# CALCULATE ROUTE
# ==========================================

if st.button(
    "🚨 Calculate Best Route",
    type="primary"
):

    if origin_id == destination_id:

        st.warning(
            "⚠️ Origin and destination must be different."
        )

    else:

        # ==================================
        # LOAD TRAFFIC INFORMATION
        # ==================================

        route_traffic_query = """
        SELECT
            location_id,
            AVG(congestion_index) AS average_congestion,
            AVG(average_speed_kmh) AS average_speed
        FROM fact_traffic_flow
        GROUP BY location_id;
        """

        route_traffic = pd.read_sql(
            route_traffic_query,
            connection
        )


        # ==================================
        # MERGE LOCATION + TRAFFIC DATA
        # ==================================

        route_df = route_locations.merge(
            route_traffic,
            on="location_id",
            how="left"
        )


        # ==================================
        # CREATE ROAD GRAPH
        # ==================================

        route_graph = nx.Graph()


        # Add nodes
        for _, row in route_df.iterrows():

            route_graph.add_node(
                row["location_id"],
                street=row["street_name"],
                latitude=row["latitude"],
                longitude=row["longitude"]
            )


        # ==================================
        # CREATE ROAD CONNECTIONS
        # ==================================

        route_ids = route_df[
            "location_id"
        ].tolist()


        for i in range(len(route_ids) - 1):

            source = route_ids[i]
            target = route_ids[i + 1]


            source_data = route_df[
                route_df["location_id"] == source
            ].iloc[0]


            target_data = route_df[
                route_df["location_id"] == target
            ].iloc[0]


            # Average speed
            average_speed = (
                source_data["average_speed"]
                +
                target_data["average_speed"]
            ) / 2


            if average_speed <= 0:

                average_speed = 1


            # ==================================
            # DISTANCE
            # ==================================

            distance = (
                (
                    (
                        source_data["latitude"]
                        -
                        target_data["latitude"]
                    ) ** 2
                    +
                    (
                        source_data["longitude"]
                        -
                        target_data["longitude"]
                    ) ** 2
                ) ** 0.5
            )


            # ==================================
            # TRAVEL TIME
            # ==================================

            travel_time = (
                distance / average_speed
            ) * 60


            # ==================================
            # CONGESTION
            # ==================================

            congestion = (
                source_data["average_congestion"]
                +
                target_data["average_congestion"]
            ) / 2


            # ==================================
            # DYNAMIC CONGESTION WEIGHT
            # ==================================

            congestion_multiplier = (
                1 + congestion / 100
            )


            dynamic_weight = (
                travel_time
                *
                congestion_multiplier
            )


            # ==================================
            # ADD EDGE
            # ==================================

            route_graph.add_edge(
                source,
                target,
                weight=dynamic_weight,
                travel_time=travel_time,
                congestion=congestion
            )


        # ==================================
        # DIJKSTRA SHORTEST PATH
        # ==================================

        try:

            best_route = nx.dijkstra_path(
                route_graph,
                origin_id,
                destination_id,
                weight="weight"
            )


            route_cost = nx.dijkstra_path_length(
                route_graph,
                origin_id,
                destination_id,
                weight="weight"
            )


            # ==================================
            # CREATE ROUTE DETAILS
            # ==================================

            route_details = []


            for i in range(len(best_route) - 1):

                source = best_route[i]
                target = best_route[i + 1]


                edge = route_graph[
                    source
                ][
                    target
                ]


                route_details.append({

                    "From": source,

                    "To": target,

                    "Congestion (%)": round(
                        edge["congestion"],
                        2
                    ),

                    "Travel Time (min)": round(
                        edge["travel_time"],
                        2
                    )
                })


            route_details_df = pd.DataFrame(
                route_details
            )


            # ==================================
            # SAVE RESULTS IN SESSION STATE
            # ==================================

            st.session_state.best_route = best_route

            st.session_state.route_cost = route_cost

            st.session_state.route_details = (
                route_details_df
            )

            st.session_state.route_origin = origin_id

            st.session_state.route_destination = (
                destination_id
            )


        except nx.NetworkXNoPath:

            st.session_state.best_route = None

            st.session_state.route_cost = None

            st.session_state.route_details = None

            st.error(
                "❌ No route exists between "
                "the selected locations."
            )


# ==========================================
# DISPLAY SAVED ROUTE RESULT
# ==========================================

if (
    st.session_state.best_route is not None
):

    st.success(
        "🚑 Optimized emergency route found!"
    )


    st.subheader(
        "🚨 Recommended Route"
    )


    st.write(
        " → ".join(
            st.session_state.best_route
        )
    )


    # ==================================
    # ROUTE SUMMARY
    # ==================================

    col1, col2 = st.columns(2)


    with col1:

        st.metric(
            "📍 Stops",
            len(
                st.session_state.best_route
            )
        )


    with col2:

        st.metric(
            "⏱️ Estimated Route Cost",
            f"{st.session_state.route_cost:.2f} min"
        )


    # ==================================
    # ROUTE DETAILS
    # ==================================

    st.subheader(
        "🛣️ Route Details"
    )


    st.dataframe(
        st.session_state.route_details,
        width="stretch"
    )


# ==========================================
# DBSCAN HOTSPOT MAP
# ==========================================

st.divider()

st.header("🔥 Traffic Hotspot Map")

hotspot_query = """
SELECT
    l.location_id,
    l.street_name,
    l.district,
    l.latitude,
    l.longitude,
    AVG(t.congestion_index) AS average_congestion
FROM fact_traffic_flow t
JOIN dim_location l
    ON t.location_id = l.location_id
GROUP BY
    l.location_id,
    l.street_name,
    l.district,
    l.latitude,
    l.longitude
ORDER BY average_congestion DESC;
"""

hotspot_df = pd.read_sql(
    hotspot_query,
    connection
)


# Create map
hotspot_map = folium.Map(
    location=[13.02, 80.22],
    zoom_start=11
)


# Add traffic locations
for _, row in hotspot_df.iterrows():

    congestion = row["average_congestion"]

    if congestion >= 70:
        radius = 12
    elif congestion >= 40:
        radius = 9
    else:
        radius = 6

    popup = folium.Popup(
        f"""
        <b>Street:</b> {row['street_name']}<br>
        <b>District:</b> {row['district']}<br>
        <b>Congestion:</b> {congestion:.2f}%
        """,
        max_width=300
    )

    folium.CircleMarker(
        location=[
            row["latitude"],
            row["longitude"]
        ],
        radius=radius,
        popup=popup,
        tooltip=row["street_name"],
        fill=True
    ).add_to(hotspot_map)

# ==========================================
# DRAW EMERGENCY ROUTE ON MAP
# ==========================================

if st.session_state.best_route is not None:

    route_coordinates = []

    for location_id in st.session_state.best_route:

        location_row = route_locations[
            route_locations["location_id"] == location_id
        ]

        if not location_row.empty:

            latitude = location_row.iloc[0]["latitude"]
            longitude = location_row.iloc[0]["longitude"]

            route_coordinates.append(
                [latitude, longitude]
            )


    # Draw route line
    if len(route_coordinates) >= 2:

        folium.PolyLine(
            route_coordinates,
            weight=6,
            opacity=0.9,
            tooltip="🚑 Optimized Emergency Route"
        ).add_to(hotspot_map)


        # Origin marker
        origin_row = route_locations[
            route_locations["location_id"]
            == st.session_state.route_origin
        ]

        if not origin_row.empty:

            folium.Marker(
                location=[
                    origin_row.iloc[0]["latitude"],
                    origin_row.iloc[0]["longitude"]
                ],
                popup="🚑 Emergency Origin",
                tooltip="🚑 Origin"
            ).add_to(hotspot_map)


        # Destination marker
        destination_row = route_locations[
            route_locations["location_id"]
            == st.session_state.route_destination
        ]

        if not destination_row.empty:

            folium.Marker(
                location=[
                    destination_row.iloc[0]["latitude"],
                    destination_row.iloc[0]["longitude"]
                ],
                popup="🏁 Emergency Destination",
                tooltip="🏁 Destination"
            ).add_to(hotspot_map)
            
# Display map
st_folium(
    hotspot_map,
    width=None,
    height=550
)