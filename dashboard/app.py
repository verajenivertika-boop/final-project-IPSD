
import pandas as pd
import numpy as np
import plotly.express as px
import streamlit as st
from supabase import create_client


# =========================================================
# 1. KONFIGURASI HALAMAN
# =========================================================

st.set_page_config(
    page_title="Earthquake Data Platform",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🌍 Earthquake Data Platform")

st.markdown(
    "Dashboard pemantauan dan eksplorasi data gempa bumi "
    "menggunakan data hasil processing USGS."
)


# =========================================================
# 2. KONEKSI SUPABASE
# =========================================================

@st.cache_resource
def connect_supabase():
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)


# =========================================================
# 3. MEMBACA DATA SUPABASE DENGAN PAGINATION
# =========================================================

@st.cache_data(ttl=300)
def load_data():

    supabase = connect_supabase()

    all_records = []
    page_size = 1000
    start = 0

    while True:

        response = (
            supabase
            .table("earthquake_facts")
            .select("*")
            .order("event_time")
            .range(start, start + page_size - 1)
            .execute()
        )

        records = response.data or []

        all_records.extend(records)

        if len(records) < page_size:
            break

        start += page_size

    data = pd.DataFrame(all_records)

    if data.empty:
        return data

    # Konversi waktu kejadian ke UTC
    data["event_time"] = pd.to_datetime(
        data["event_time"],
        utc=True,
        errors="coerce",
        format="mixed"
    )

    # Konversi kolom numerik
    numeric_columns = [
        "magnitude",
        "longitude",
        "latitude",
        "depth_km",
        "tsunami",
        "utc_hour"
    ]

    for column in numeric_columns:
        if column in data.columns:
            data[column] = pd.to_numeric(
                data[column],
                errors="coerce"
            )

    # Menangani nilai kosong
    data["alert"] = data["alert"].fillna(
        "Tidak tersedia"
    )

    data["magnitude_tier"] = (
        data["magnitude_tier"]
        .fillna("Tidak tersedia")
        .astype(str)
    )

    data["depth_zone"] = (
        data["depth_zone"]
        .fillna("Tidak tersedia")
        .astype(str)
    )

    data["location"] = data["location"].fillna(
        "Lokasi tidak tersedia"
    )

    # Tanggal UTC untuk filter
    data["utc_date"] = (
        data["event_time"].dt.date
    )

    # Hanya menghapus data yang tidak memiliki informasi utama
    data = data.dropna(
        subset=[
            "event_id",
            "event_time",
            "magnitude",
            "depth_km"
        ]
    )

    return data


# =========================================================
# 4. MENAMPILKAN STATUS KONEKSI
# =========================================================

try:

    df = load_data()

except Exception as error:

    st.error("Gagal mengambil data dari Supabase.")
    st.exception(error)

    st.info(
        "Periksa Project URL, Publishable Key, "
        "nama tabel, dan izin akses tabel earthquake_facts."
    )

    st.stop()


if df.empty:

    st.warning("Tabel earthquake_facts belum memiliki data.")
    st.stop()


st.success(
    f"Berhasil terhubung ke Supabase: "
    f"{len(df):,} record berhasil dibaca."
)

st.caption(
    "Sumber data: Supabase PostgreSQL | "
    "Tabel: earthquake_facts"
)


# =========================================================
# 5. SIDEBAR FILTER
# =========================================================

st.sidebar.title("🔎 Filter Data")
st.sidebar.caption(
    "Gunakan filter untuk mengeksplorasi data gempa."
)

min_date = df["utc_date"].min()
max_date = df["utc_date"].max()

date_range = st.sidebar.date_input(
    "Rentang tanggal UTC",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date = min_date
    end_date = max_date


# Filter lokasi
locations = sorted(
    df["location"].dropna().unique().tolist()
)

selected_locations = st.sidebar.multiselect(
    "Lokasi kejadian",
    options=locations,
    default=locations
)


# Filter jam UTC
selected_hours = st.sidebar.slider(
    "Rentang jam UTC",
    min_value=0,
    max_value=23,
    value=(0, 23)
)


# Filter magnitude
magnitude_min = float(df["magnitude"].min())
magnitude_max = float(df["magnitude"].max())

magnitude_range = st.sidebar.slider(
    "Rentang magnitude",
    min_value=magnitude_min,
    max_value=magnitude_max,
    value=(magnitude_min, magnitude_max),
    step=0.01
)


# Filter kategori magnitude
magnitude_options = sorted(
    df["magnitude_tier"].unique().tolist()
)

selected_magnitude_tiers = st.sidebar.multiselect(
    "Kategori magnitude",
    options=magnitude_options,
    default=magnitude_options
)


# Filter kedalaman
depth_options = sorted(
    df["depth_zone"].unique().tolist()
)

selected_depth_zones = st.sidebar.multiselect(
    "Kategori kedalaman",
    options=depth_options,
    default=depth_options
)


# Filter tsunami
tsunami_filter = st.sidebar.selectbox(
    "Status tsunami",
    options=["Semua", "Ya", "Tidak"]
)


# Filter alert
alert_options = sorted(
    df["alert"].unique().tolist()
)

selected_alerts = st.sidebar.multiselect(
    "Status alert",
    options=alert_options,
    default=alert_options
)


# =========================================================
# 6. FILTER DATA
# =========================================================

filtered_df = df.copy()

filtered_df = filtered_df[
    (filtered_df["utc_date"] >= start_date)
    & (filtered_df["utc_date"] <= end_date)
]

filtered_df = filtered_df[
    filtered_df["location"].isin(selected_locations)
]

filtered_df = filtered_df[
    (filtered_df["utc_hour"] >= selected_hours[0])
    & (filtered_df["utc_hour"] <= selected_hours[1])
]

filtered_df = filtered_df[
    (filtered_df["magnitude"] >= magnitude_range[0])
    & (filtered_df["magnitude"] <= magnitude_range[1])
]

filtered_df = filtered_df[
    filtered_df["magnitude_tier"].isin(
        selected_magnitude_tiers
    )
]

filtered_df = filtered_df[
    filtered_df["depth_zone"].isin(
        selected_depth_zones
    )
]

if tsunami_filter == "Ya":

    filtered_df = filtered_df[
        filtered_df["tsunami"] == 1
    ]

elif tsunami_filter == "Tidak":

    filtered_df = filtered_df[
        filtered_df["tsunami"] == 0
    ]

filtered_df = filtered_df[
    filtered_df["alert"].isin(selected_alerts)
]


# =========================================================
# 7. KPI DASHBOARD
# =========================================================

st.divider()

st.subheader("📊 Ringkasan Data")

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(
        "Total Data Terfilter",
        f"{len(filtered_df):,}"
    )

with col2:

    st.metric(
        "Total Data Database",
        f"{len(df):,}"
    )

with col3:

    average_magnitude = (
        filtered_df["magnitude"].mean()
        if not filtered_df.empty else 0
    )

    st.metric(
        "Rata-rata Magnitude",
        f"{average_magnitude:.2f}"
        if not filtered_df.empty else "-"
    )

with col4:

    tsunami_count = int(
        (filtered_df["tsunami"] == 1).sum()
    )

    st.metric(
        "Kejadian Tsunami",
        f"{tsunami_count:,}"
    )


# =========================================================
# 8. TREN KEJADIAN GEMPA
# =========================================================

st.divider()

st.subheader("📈 Tren Kejadian Gempa")

if not filtered_df.empty:

    trend_data = (
        filtered_df
        .groupby("utc_date")
        .size()
        .reset_index(name="total")
    )

    trend_data["utc_date"] = (
        trend_data["utc_date"].astype(str)
    )

    fig_trend = px.line(
        trend_data,
        x="utc_date",
        y="total",
        markers=True,
        title="Jumlah Kejadian Gempa per Hari UTC",
        labels={
            "utc_date": "Tanggal UTC",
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

    st.info("Tidak ada data sesuai filter.")


# =========================================================
# 9. DISTRIBUSI MAGNITUDE DAN DEPTH
# =========================================================

st.divider()

st.subheader("📉 Distribusi Magnitude dan Depth")

col1, col2 = st.columns(2)

with col1:

    if not filtered_df.empty:

        fig_magnitude = px.histogram(
            filtered_df,
            x="magnitude",
            nbins=25,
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
            x="depth_km",
            nbins=25,
            title="Distribusi Kedalaman Gempa",
            labels={
                "depth_km": "Kedalaman (km)",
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
# 10. LOKASI DENGAN KEJADIAN TERBANYAK
# =========================================================

st.divider()

st.subheader("🌎 Lokasi dengan Kejadian Terbanyak")

if not filtered_df.empty:

    location_data = (
        filtered_df
        .groupby("location")
        .size()
        .reset_index(name="total")
        .sort_values(
            "total",
            ascending=False
        )
        .head(10)
    )

    fig_location = px.bar(
        location_data,
        x="total",
        y="location",
        orientation="h",
        text="total",
        title="10 Lokasi dengan Jumlah Kejadian Terbanyak",
        labels={
            "location": "Lokasi",
            "total": "Jumlah Kejadian"
        }
    )

    fig_location.update_layout(
        yaxis={"categoryorder": "total ascending"}
    )

    st.plotly_chart(
        fig_location,
        use_container_width=True
    )

else:

    st.info("Tidak ada data lokasi.")


# =========================================================
# 11. PETA EPICENTER
# =========================================================

st.divider()

st.subheader("🗺️ Peta Persebaran Epicenter")

map_data = filtered_df.dropna(
    subset=["latitude", "longitude"]
).copy()

if not map_data.empty:

    map_data["marker_size"] = (
        map_data["magnitude"].abs() + 1
    )

    fig_map = px.scatter_geo(
        map_data,
        lat="latitude",
        lon="longitude",
        color="magnitude",
        size="marker_size",
        size_max=15,
        hover_name="location",
        hover_data={
            "magnitude": True,
            "depth_km": True,
            "event_time": True,
            "latitude": False,
            "longitude": False,
            "marker_size": False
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

    st.caption(
        f"Menampilkan {len(map_data):,} titik "
        "dengan koordinat valid."
    )

else:

    st.info("Tidak ada koordinat yang dapat ditampilkan.")


# =========================================================
# 12. DATA EXPLORER
# =========================================================

st.divider()

st.subheader("📋 Data Explorer")

search_text = st.text_input(
    "Cari data berdasarkan lokasi atau Event ID",
    placeholder="Contoh: Alaska atau nc75472086"
)

explorer_df = filtered_df.copy()

if search_text:

    search_mask = (
        explorer_df["location"].str.contains(
            search_text,
            case=False,
            na=False
        )
        |
        explorer_df["event_id"].astype(str).str.contains(
            search_text,
            case=False,
            na=False
        )
    )

    explorer_df = explorer_df[search_mask]


display_columns = [
    "event_id",
    "event_time",
    "location",
    "magnitude",
    "magnitude_tier",
    "depth_km",
    "depth_zone",
    "tsunami",
    "alert"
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
# 13. PIPELINE RUN HISTORY
# =========================================================

st.divider()

st.subheader("⚙️ Pipeline Run History")

try:
    supabase = connect_supabase()

    audit_response = (
        supabase
        .table("etl_audit")
        .select("*")
        .order("executed_at", desc=True)
        .execute()
    )

    audit_df = pd.DataFrame(audit_response.data or [])

    if not audit_df.empty:

        audit_df["executed_at"] = pd.to_datetime(
            audit_df["executed_at"],
            utc=True,
            errors="coerce"
        )

        latest = audit_df.iloc[0]

        # Ringkasan proses ETL terakhir
        st.markdown("### Ringkasan Eksekusi Terakhir")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Status Pipeline",
                str(latest["process_status"])
            )

        with col2:
            st.metric(
                "Total Raw",
                f"{int(latest['total_raw']):,}"
            )

        with col3:
            st.metric(
                "Total Clean",
                f"{int(latest['total_clean']):,}"
            )

        with col4:
            st.metric(
                "Total Rejected",
                f"{int(latest['total_rejected']):,}"
            )

        st.caption(
            f"Proses: {latest['process_name']} | "
            f"Eksekusi: {latest['executed_at']}"
        )

        # Riwayat seluruh eksekusi
        st.markdown("### Riwayat Eksekusi ETL")

        display_audit = audit_df[
            [
                "id",
                "process_name",
                "process_status",
                "total_raw",
                "total_clean",
                "total_rejected",
                "executed_at"
            ]
        ].copy()

        display_audit.columns = [
            "ID",
            "Nama Proses",
            "Status",
            "Total Raw",
            "Total Clean",
            "Total Rejected",
            "Waktu Eksekusi UTC"
        ]

        st.dataframe(
            display_audit,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("Belum ada riwayat eksekusi ETL.")

except Exception as error:

    st.error("Gagal membaca riwayat ETL dari Supabase.")
    st.exception(error)

# =========================================================
# 14. FOOTER
# =========================================================

st.divider()

st.caption(
    "Time-Windowed Cloud Data Platform | "
    "Member 3 - Dashboard & Cloud Deployment Engineer"
)

st.caption(
    "Data source: Supabase PostgreSQL | "
    "Table: earthquake_facts"
)
