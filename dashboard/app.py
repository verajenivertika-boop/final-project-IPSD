
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime, timedelta, timezone

# =========================================================
# 1. KONFIGURASI HALAMAN
# =========================================================

st.set_page_config(
    page_title="Earthquake Data Platform",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# 2. DATA DEMONSTRASI
# =========================================================

@st.cache_data
def generate_demo_data():

    np.random.seed(42)

    total_data = 500

    locations = [
        ("Indonesia", -6.2, 106.8),
        ("Japan", 36.2, 138.2),
        ("Philippines", 12.8, 121.8),
        ("United States", 37.0, -119.0),
        ("Chile", -33.4, -70.6),
        ("New Zealand", -41.2, 174.8),
        ("Turkey", 39.0, 35.0),
        ("Mexico", 23.6, -102.5),
        ("Papua New Guinea", -6.3, 143.9),
        ("India", 20.5, 78.9)
    ]

    countries = []
    latitudes = []
    longitudes = []

    for _ in range(total_data):
        country, lat, lon = locations[
            np.random.randint(0, len(locations))
        ]

        countries.append(country)
        latitudes.append(lat + np.random.normal(0, 2))
        longitudes.append(lon + np.random.normal(0, 2))

    now = datetime.now(timezone.utc)

    timestamps = [
        now - timedelta(
            hours=int(np.random.randint(0, 24 * 30))
        )
        for _ in range(total_data)
    ]

    magnitude = np.round(
        np.random.uniform(1.0, 7.5, total_data), 1
    )

    depth = np.round(
        np.random.uniform(1, 300, total_data), 1
    )

    tsunami = np.random.choice(
        [0, 1], total_data, p=[0.85, 0.15]
    )

    alert = np.random.choice(
        ["green", "yellow", "orange", "red"],
        total_data,
        p=[0.65, 0.20, 0.10, 0.05]
    )

    event_type = np.random.choice(
        ["earthquake", "quarry blast", "explosion"],
        total_data,
        p=[0.92, 0.05, 0.03]
    )

    data = pd.DataFrame({
        "time": timestamps,
        "country": countries,
        "latitude": latitudes,
        "longitude": longitudes,
        "magnitude": magnitude,
        "depth": depth,
        "tsunami": tsunami,
        "alert": alert,
        "event_type": event_type
    })

    data["time"] = pd.to_datetime(
        data["time"], utc=True
    )

    data["magnitude_category"] = pd.cut(
        data["magnitude"],
        bins=[0, 2, 4, 6, 10],
        labels=["Low", "Moderate", "Strong", "Major"],
        include_lowest=True
    )

    data["depth_category"] = pd.cut(
        data["depth"],
        bins=[0, 70, 300, 1000],
        labels=["Shallow", "Intermediate", "Deep"],
        include_lowest=True
    )

    data["region"] = data["country"]

    return data


df = generate_demo_data()

# =========================================================
# 3. HEADER
# =========================================================

st.title("🌍 Earthquake Data Platform")

st.markdown(
    """
    Dashboard pemantauan dan visualisasi data kejadian gempa bumi
    berbasis cloud data platform.
    """
)

st.warning(
    "Mode demonstrasi: data yang ditampilkan masih berupa data buatan "
    "dan belum terhubung dengan API maupun Supabase."
)

st.divider()

# =========================================================
# 4. SIDEBAR FILTER
# =========================================================

st.sidebar.title("🔎 Filter Data")

st.sidebar.caption("Gunakan filter untuk mengeksplorasi data.")

min_date = df["time"].min().date()
max_date = df["time"].max().date()

date_range = st.sidebar.date_input(
    "Rentang tanggal UTC",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

countries_selected = st.sidebar.multiselect(
    "Negara / Wilayah",
    options=sorted(df["country"].unique()),
    default=sorted(df["country"].unique())
)

magnitude_min = float(df["magnitude"].min())
magnitude_max = float(df["magnitude"].max())

magnitude_range = st.sidebar.slider(
    "Rentang magnitude",
    min_value=0.0,
    max_value=10.0,
    value=(
        max(0.0, magnitude_min),
        min(10.0, magnitude_max)
    ),
    step=0.1
)

magnitude_categories = st.sidebar.multiselect(
    "Kategori magnitude",
    options=["Low", "Moderate", "Strong", "Major"],
    default=["Low", "Moderate", "Strong", "Major"]
)

depth_categories = st.sidebar.multiselect(
    "Kategori kedalaman",
    options=["Shallow", "Intermediate", "Deep"],
    default=["Shallow", "Intermediate", "Deep"]
)

tsunami_filter = st.sidebar.selectbox(
    "Status tsunami",
    options=["Semua", "Ya", "Tidak"]
)

alert_filter = st.sidebar.multiselect(
    "Alert",
    options=["green", "yellow", "orange", "red"],
    default=["green", "yellow", "orange", "red"]
)

event_types = st.sidebar.multiselect(
    "Jenis kejadian",
    options=sorted(df["event_type"].unique()),
    default=sorted(df["event_type"].unique())
)

# =========================================================
# 5. FILTER DATA
# =========================================================

filtered_df = df.copy()

filtered_df = filtered_df[
    (filtered_df["time"].dt.date >= start_date)
    & (filtered_df["time"].dt.date <= end_date)
]

filtered_df = filtered_df[
    filtered_df["country"].isin(countries_selected)
]

filtered_df = filtered_df[
    (filtered_df["magnitude"] >= magnitude_range[0])
    & (filtered_df["magnitude"] <= magnitude_range[1])
]

filtered_df = filtered_df[
    filtered_df["magnitude_category"].astype(str).isin(
        magnitude_categories
    )
]

filtered_df = filtered_df[
    filtered_df["depth_category"].astype(str).isin(
        depth_categories
    )
]

if tsunami_filter == "Ya":
    filtered_df = filtered_df[filtered_df["tsunami"] == 1]
elif tsunami_filter == "Tidak":
    filtered_df = filtered_df[filtered_df["tsunami"] == 0]

filtered_df = filtered_df[
    filtered_df["alert"].isin(alert_filter)
]

filtered_df = filtered_df[
    filtered_df["event_type"].isin(event_types)
]

# =========================================================
# 6. KPI CARDS
# =========================================================

st.subheader("📊 Ringkasan Data")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="Total Data Terfilter",
        value=f"{len(filtered_df):,}"
    )

with col2:
    st.metric(
        label="Total Data Database",
        value=f"{len(df):,}",
        help="Saat ini menggunakan total data demonstrasi."
    )

with col3:
    if not filtered_df.empty:
        average_magnitude = filtered_df["magnitude"].mean()
        average_value = f"{average_magnitude:.2f}"
    else:
        average_value = "0.00"

    st.metric(
        label="Rata-rata Magnitude",
        value=average_value
    )

with col4:
    tsunami_count = int(
        (filtered_df["tsunami"] == 1).sum()
    )

    st.metric(
        label="Potensi Tsunami",
        value=f"{tsunami_count:,}"
    )

st.divider()

# =========================================================
# 7. GRAFIK TREN WAKTU
# =========================================================

st.subheader("📈 Tren Kejadian Gempa")

if not filtered_df.empty:

    trend_data = filtered_df.copy()

    trend_data["date"] = (
        trend_data["time"].dt.strftime("%Y-%m-%d")
    )

    trend_data = (
        trend_data.groupby("date")
        .size()
        .reset_index(name="total")
    )

    fig_trend = px.line(
        trend_data,
        x="date",
        y="total",
        markers=True,
        title="Jumlah Kejadian Berdasarkan Tanggal UTC",
        labels={
            "date": "Tanggal UTC",
            "total": "Jumlah Kejadian"
        }
    )

    fig_trend.update_layout(
        hovermode="x unified"
    )

    st.plotly_chart(
        fig_trend,
        use_container_width=True
    )

else:
    st.info("Tidak ada data yang sesuai dengan filter.")

# =========================================================
# 8. DISTRIBUSI MAGNITUDE DAN DEPTH
# =========================================================

st.subheader("📉 Distribusi Magnitude dan Depth")

col1, col2 = st.columns(2)

with col1:

    if not filtered_df.empty:

        fig_magnitude = px.histogram(
            filtered_df,
            x="magnitude",
            nbins=20,
            title="Distribusi Magnitude",
            labels={
                "magnitude": "Magnitude",
                "count": "Jumlah Kejadian"
            }
        )

        st.plotly_chart(
            fig_magnitude,
            use_container_width=True
        )

    else:
        st.info("Tidak ada data magnitude.")

with col2:

    if not filtered_df.empty:

        fig_depth = px.histogram(
            filtered_df,
            x="depth",
            nbins=20,
            title="Distribusi Kedalaman Gempa",
            labels={
                "depth": "Depth (km)",
                "count": "Jumlah Kejadian"
            }
        )

        st.plotly_chart(
            fig_depth,
            use_container_width=True
        )

    else:
        st.info("Tidak ada data depth.")

# =========================================================
# 9. WILAYAH TERDAMPAK
# =========================================================

st.subheader("🌎 Wilayah dengan Kejadian Terbanyak")

if not filtered_df.empty:

    region_data = (
        filtered_df.groupby("country")
        .size()
        .reset_index(name="total")
        .sort_values("total", ascending=False)
    )

    fig_region = px.bar(
        region_data,
        x="country",
        y="total",
        text="total",
        title="Jumlah Kejadian per Negara",
        labels={
            "country": "Negara",
            "total": "Jumlah Kejadian"
        }
    )

    fig_region.update_layout(
        xaxis_title="Negara",
        yaxis_title="Jumlah Kejadian"
    )

    st.plotly_chart(
        fig_region,
        use_container_width=True
    )

else:
    st.info("Tidak ada data wilayah.")

# =========================================================
# 10. PETA EPICENTER
# =========================================================

st.subheader("🗺️ Peta Persebaran Epicenter")

if not filtered_df.empty:

    fig_map = px.scatter_geo(
        filtered_df,
        lat="latitude",
        lon="longitude",
        color="magnitude",
        size="magnitude",
        hover_name="country",
        hover_data={
            "magnitude": True,
            "depth": True,
            "time": True,
            "latitude": False,
            "longitude": False
        },
        color_continuous_scale="Turbo",
        projection="natural earth",
        title="Lokasi Epicenter Gempa"
    )

    fig_map.update_geos(
        showland=True,
        showcountries=True,
        showocean=True,
        oceancolor="LightBlue"
    )

    st.plotly_chart(
        fig_map,
        use_container_width=True
    )

else:
    st.info("Tidak ada lokasi yang dapat ditampilkan.")

# =========================================================
# 11. DATA EXPLORER
# =========================================================

st.subheader("📋 Data Explorer")

search_text = st.text_input(
    "Cari negara atau jenis kejadian",
    placeholder="Contoh: Indonesia atau earthquake"
)

explorer_df = filtered_df.copy()

if search_text:
    search_mask = (
        explorer_df["country"].str.contains(
            search_text,
            case=False,
            na=False
        )
        |
        explorer_df["event_type"].str.contains(
            search_text,
            case=False,
            na=False
        )
    )

    explorer_df = explorer_df[search_mask]

display_columns = [
    "time",
    "country",
    "magnitude",
    "depth",
    "magnitude_category",
    "depth_category",
    "tsunami",
    "alert",
    "event_type"
]

st.dataframe(
    explorer_df[display_columns],
    use_container_width=True,
    hide_index=True
)

st.caption(
    f"Menampilkan {len(explorer_df):,} dari "
    f"{len(filtered_df):,} data setelah filter."
)

# =========================================================
# 12. PIPELINE RUN HISTORY
# =========================================================

st.divider()

st.subheader("⚙️ Pipeline Run History")

st.info(
    "Riwayat pipeline belum terhubung ke proses ingestion dan ETL. "
    "Informasi di bawah merupakan status demonstrasi."
)

pipeline_history = pd.DataFrame({
    "Pipeline": [
        "Data Ingestion",
        "Data Processing",
        "Data Quality Check",
        "Database Loading"
    ],
    "Status": [
        "Waiting for integration",
        "Waiting for integration",
        "Waiting for integration",
        "Waiting for integration"
    ],
    "Information": [
        "Menunggu integrasi API",
        "Menunggu hasil pemrosesan PySpark",
        "Menunggu quality gates",
        "Menunggu koneksi Supabase"
    ]
})

st.dataframe(
    pipeline_history,
    use_container_width=True,
    hide_index=True
)

# =========================================================
# 13. FOOTER
# =========================================================

st.divider()

st.caption(
    "Time-Windowed Cloud Data Platform | "
    "Dashboard & Cloud Deployment Engineer | "
    "Member 3"
)

st.caption(
    "Versi pengembangan awal — data demonstrasi, "
    "belum terhubung dengan sumber data produksi."
)
