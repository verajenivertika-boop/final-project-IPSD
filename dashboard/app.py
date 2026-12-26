
import streamlit as st
import pandas as pd
import plotly.express as px
from supabase import create_client

st.set_page_config(
    page_title="Earthquake Dashboard",
    page_icon="🌍",
    layout="wide"
)

st.title("🌍 Global Earthquake Dashboard")
st.caption("USGS Earthquake Data | 1–12 December 2026")

# =========================
# SUPABASE CONNECTION
# =========================

@st.cache_data(ttl=300)
def load_data():
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    supabase = create_client(url, key)

    rows = []
    start = 0
    batch_size = 1000

    while True:
        response = (
            supabase.table("earthquake_facts")
            .select("*")
            .order("event_time")
            .range(start, start + batch_size - 1)
            .execute()
        )

        batch = response.data

        if not batch:
            break

        rows.extend(batch)

        if len(batch) < batch_size:
            break

        start += batch_size

    df = pd.DataFrame(rows)

    if df.empty:
        return df

    # Convert columns
    df["time"] = pd.to_datetime(
        df["event_time"],
        format="ISO8601",
        utc=True,
        errors="coerce"
    )

    df["magnitude"] = pd.to_numeric(
        df["magnitude"], errors="coerce"
    )

    df["depth"] = pd.to_numeric(
        df["depth_km"], errors="coerce"
    )

    df["latitude"] = pd.to_numeric(
        df["latitude"], errors="coerce"
    )

    df["longitude"] = pd.to_numeric(
        df["longitude"], errors="coerce"
    )

    df["tsunami"] = pd.to_numeric(
        df["tsunami"], errors="coerce"
    ).fillna(0)

    df["country"] = df["location"].fillna("Unknown")
    df["alert"] = df["alert"].fillna("Unknown")
    df["magnitude_category"] = df["magnitude_tier"].fillna("Unknown")
    df["depth_category"] = df["depth_zone"].fillna("Unknown")

    df = df.dropna(subset=["time", "magnitude", "latitude", "longitude"])

    return df


@st.cache_data(ttl=300)
def load_audit():
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    supabase = create_client(url, key)

    response = (
        supabase.table("etl_audit")
        .select("*")
        .order("executed_at", desc=True)
        .limit(20)
        .execute()
    )

    return pd.DataFrame(response.data)


# =========================
# LOAD DATA
# =========================

try:
    df = load_data()

    if df.empty:
        st.warning("Tidak ada data gempa yang ditemukan.")
        st.stop()

except Exception as e:
    st.error("Gagal mengambil data dari Supabase.")
    st.code(str(e))
    st.stop()


# =========================
# SIDEBAR FILTER
# =========================

st.sidebar.header("Filter Data")

min_date = df["time"].min().date()
max_date = df["time"].max().date()

date_range = st.sidebar.date_input(
    "Tanggal kejadian",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

filtered = df.copy()

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range

    filtered = filtered[
        (filtered["time"].dt.date >= start_date) &
        (filtered["time"].dt.date <= end_date)
    ]

min_mag = float(filtered["magnitude"].min())
max_mag = float(filtered["magnitude"].max())

if min_mag == max_mag:
    mag_range = (min_mag, max_mag)
else:
    mag_range = st.sidebar.slider(
        "Rentang magnitudo",
        min_value=min_mag,
        max_value=max_mag,
        value=(min_mag, max_mag)
    )

filtered = filtered[
    (filtered["magnitude"] >= mag_range[0]) &
    (filtered["magnitude"] <= mag_range[1])
]

categories = sorted(
    filtered["magnitude_category"].dropna().unique().tolist()
)

selected_categories = st.sidebar.multiselect(
    "Kategori magnitudo",
    categories,
    default=categories
)

filtered = filtered[
    filtered["magnitude_category"].isin(selected_categories)
]

depth_categories = sorted(
    filtered["depth_category"].dropna().unique().tolist()
)

selected_depth = st.sidebar.multiselect(
    "Zona kedalaman",
    depth_categories,
    default=depth_categories
)

filtered = filtered[
    filtered["depth_category"].isin(selected_depth)
]

tsunami_filter = st.sidebar.selectbox(
    "Status tsunami",
    ["Semua", "Ya", "Tidak"]
)

if tsunami_filter == "Ya":
    filtered = filtered[filtered["tsunami"] == 1]
elif tsunami_filter == "Tidak":
    filtered = filtered[filtered["tsunami"] == 0]


# =========================
# KPI
# =========================

st.header("Ringkasan Data")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Gempa",
    f"{len(filtered):,}"
)

col2.metric(
    "Rata-rata Magnitudo",
    f"{filtered['magnitude'].mean():.2f}"
)

col3.metric(
    "Magnitudo Maksimum",
    f"{filtered['magnitude'].max():.2f}"
)

col4.metric(
    "Gempa Pemicu Tsunami",
    int((filtered["tsunami"] == 1).sum())
)

st.divider()


# =========================
# TIME TREND
# =========================

st.subheader("Tren Kejadian Gempa")

daily = (
    filtered.assign(date=filtered["time"].dt.date)
    .groupby("date")
    .size()
    .reset_index(name="total_earthquakes")
)

if not daily.empty:
    fig = px.line(
        daily,
        x="date",
        y="total_earthquakes",
        markers=True,
        title="Jumlah Gempa per Hari"
    )
    st.plotly_chart(fig, use_container_width=True)

st.divider()


# =========================
# MAGNITUDE ANALYSIS
# =========================

left, right = st.columns(2)

with left:
    st.subheader("Distribusi Magnitudo")

    fig = px.histogram(
        filtered,
        x="magnitude",
        nbins=25,
        title="Distribusi Magnitudo Gempa"
    )

    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Kategori Magnitudo")

    mag_summary = (
        filtered["magnitude_category"]
        .value_counts()
        .reset_index()
    )

    mag_summary.columns = [
        "category",
        "total"
    ]

    fig = px.bar(
        mag_summary,
        x="category",
        y="total",
        color="category",
        title="Jumlah Gempa berdasarkan Kategori"
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()


# =========================
# DEPTH ANALYSIS
# =========================

left, right = st.columns(2)

with left:
    st.subheader("Distribusi Kedalaman")

    fig = px.histogram(
        filtered,
        x="depth",
        nbins=25,
        title="Distribusi Kedalaman Gempa"
    )

    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Zona Kedalaman")

    depth_summary = (
        filtered["depth_category"]
        .value_counts()
        .reset_index()
    )

    depth_summary.columns = [
        "depth_zone",
        "total"
    ]

    fig = px.pie(
        depth_summary,
        names="depth_zone",
        values="total",
        title="Proporsi Zona Kedalaman"
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

# =========================
# EARTHQUAKE MAP
# =========================

st.subheader("Peta Persebaran Gempa")

map_df = filtered.copy()

map_df["latitude"] = pd.to_numeric(
    map_df["latitude"], errors="coerce"
)

map_df["longitude"] = pd.to_numeric(
    map_df["longitude"], errors="coerce"
)

map_df["magnitude"] = pd.to_numeric(
    map_df["magnitude"], errors="coerce"
)

map_df = map_df.dropna(
    subset=["latitude", "longitude", "magnitude"]
)

map_df = map_df[
    map_df["latitude"].between(-90, 90) &
    map_df["longitude"].between(-180, 180)
]

if not map_df.empty:
    # Ukuran titik dibuat positif
    map_df["map_size"] = map_df["magnitude"].clip(lower=0.1)

    fig = px.scatter_geo(
        map_df,
        lat="latitude",
        lon="longitude",
        color="magnitude",
        size="map_size",
        size_max=12,
        hover_name="country",
        hover_data=["magnitude", "depth", "time"],
        color_continuous_scale="YlOrRd",
        title="Lokasi Episentrum Gempa"
    )

    fig.update_geos(
        showland=True,
        showcountries=True,
        showocean=True
    )

    st.plotly_chart(fig, use_container_width=True)
else:
    st.warning("Tidak ada koordinat gempa yang valid untuk ditampilkan.")



# =========================
# DATA EXPLORER
# =========================

st.subheader("Data Gempa")

search = st.text_input(
    "Cari lokasi gempa"
)

display_df = filtered.copy()

if search:
    display_df = display_df[
        display_df["country"].str.contains(
            search,
            case=False,
            na=False
        )
    ]

columns_to_show = [
    "event_id",
    "time",
    "magnitude",
    "country",
    "depth",
    "latitude",
    "longitude",
    "tsunami",
    "alert",
    "magnitude_category",
    "depth_category"
]

st.dataframe(
    display_df[columns_to_show],
    use_container_width=True,
    hide_index=True
)

csv = display_df[columns_to_show].to_csv(index=False).encode("utf-8")

st.download_button(
    "Download Data CSV",
    data=csv,
    file_name="earthquake_data.csv",
    mime="text/csv"
)

st.divider()

# =========================
# PIPELINE AUDIT
# =========================

st.subheader("Riwayat Pipeline ETL")

try:
    audit_df = load_audit()

    if not audit_df.empty:
        st.success(f"Berhasil memuat {len(audit_df)} riwayat pipeline.")

        st.dataframe(
            audit_df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Belum ada riwayat pipeline.")

except Exception as e:
    st.error("Gagal mengambil riwayat pipeline.")
    st.code(str(e))

st.caption(
    "Data source: USGS Earthquake API | "
    "Database: Supabase PostgreSQL | "
    "Dashboard: Streamlit"
)

