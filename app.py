from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px


# ==========================================
# 1. KONFIGURASI DASHBOARD
# ==========================================

st.set_page_config(
    page_title="ASEAN Development Insights",
    page_icon="🌏",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "asean_development.csv"


# ==========================================
# 2. MEMUAT DATASET
# ==========================================

@st.cache_data
def load_data():
    df = pd.read_csv(DATA_FILE)

    df["Year"] = pd.to_numeric(
        df["Year"], errors="coerce"
    )

    df["Value"] = pd.to_numeric(
        df["Value"], errors="coerce"
    )

    return df


try:
    df = load_data()
except FileNotFoundError:
    st.error(
        "Dataset tidak ditemukan. "
        "Pastikan file berada di data/asean_development.csv."
    )
    st.stop()


# ==========================================
# 3. JUDUL DASHBOARD
# ==========================================

st.title("🌏 ASEAN Development Insights")

st.subheader(
    "Analisis Perkembangan Sosial dan Ekonomi "
    "Negara-Negara ASEAN"
)

st.markdown(
    """
    Dashboard interaktif untuk mengeksplorasi perkembangan
    sosial dan ekonomi negara-negara ASEAN berdasarkan
    indikator World Development Indicators (World Bank)
    selama periode 2015–2024.
    """
)

st.divider()


# ==========================================
# 4. SIDEBAR DAN FILTER
# ==========================================

st.sidebar.title("Pengaturan Analisis")

countries = sorted(df["Country"].dropna().unique())

selected_countries = st.sidebar.multiselect(
    "Pilih Negara",
    options=countries,
    default=countries
)

min_year = int(df["Year"].min())
max_year = int(df["Year"].max())

selected_years = st.sidebar.slider(
    "Rentang Tahun",
    min_value=min_year,
    max_value=max_year,
    value=(min_year, max_year)
)

indicators = {
    "GDP_per_capita": "GDP per Capita (US$)",
    "GDP_growth": "GDP Growth (%)",
    "Inflation": "Inflation (%)",
    "Population": "Population (People)",
    "Life_expectancy": "Life Expectancy (Years)",
    "Internet_users": "Internet Users (%)"
}

selected_indicator = st.sidebar.selectbox(
    "Pilih Indikator",
    options=list(indicators.keys()),
    format_func=lambda x: indicators[x]
)


# ==========================================
# 5. FILTER DATA
# ==========================================

if not selected_countries:
    st.warning("Silakan pilih minimal satu negara pada panel filter di sebelah kiri.")
    st.stop()

filtered_df = df[
    (df["Country"].isin(selected_countries))
    & (df["Year"] >= selected_years[0])
    & (df["Year"] <= selected_years[1])
].copy()

indicator_df = filtered_df[
    filtered_df["Indicator"] == selected_indicator
].copy()

indicator_df = indicator_df.sort_values("Year")


# ==========================================
# 6. RINGKASAN DATASET
# ==========================================

st.header("Ringkasan Dataset")

total_countries = filtered_df["Country"].nunique()
total_years = filtered_df["Year"].nunique()
total_observations = len(filtered_df)
missing_values = filtered_df["Value"].isna().sum()

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Jumlah Negara",
    total_countries
)

col2.metric(
    "Periode Tahun",
    total_years
)

col3.metric(
    "Jumlah Observasi",
    f"{total_observations:,}"
)

col4.metric(
    "Nilai Kosong",
    int(missing_values)
)

st.caption(
    "Ringkasan mengikuti negara dan rentang tahun "
    "yang dipilih pada panel filter."
)

st.divider()


# ==========================================
# 7. VISUALISASI TREN
# ==========================================

st.header("Tren Perkembangan Indikator")
st.markdown(
    f"Menampilkan perkembangan **{indicators[selected_indicator]}** "
    "berdasarkan negara dan tahun yang dipilih."
)

# Opsi skala logaritmik khusus untuk indikator populasi
use_log_scale = False
if "pop" in selected_indicator.lower() or "population" in indicators[selected_indicator].lower():
    use_log_scale = st.checkbox(
        "Gunakan Skala Logaritmik (Direkomendasikan agar tren negara berpopulasi kecil mudah dibaca)",
        value=True
    )

if not indicator_df["Value"].notna().any():
    st.warning(
        "Tidak terdapat nilai yang tersedia untuk "
        "indikator dan filter yang dipilih."
    )
else:
    trend_data = indicator_df.sort_values(
        ["Country", "Year"]
    )

    fig_line = px.line(
        trend_data,
        x="Year",
        y="Value",
        color="Country",
        markers=True,
        log_y=use_log_scale,
        title=f"Tren {indicators[selected_indicator]}",
        labels={
            "Year": "Tahun",
            "Value": indicators[selected_indicator],
            "Country": "Negara"
        }
    )

    # Mempertahankan celah pada data yang kosong
    fig_line.update_traces(
        connectgaps=False
    )

    fig_line.update_layout(
        hovermode="x unified",
        legend_title_text="Negara",
        xaxis=dict(
            dtick=1
        )
    )

    st.plotly_chart(
        fig_line,
        use_container_width=True
    )


# ==========================================
# 8. PERBANDINGAN ANTARNEGARA
# ==========================================

st.divider()

st.header("Perbandingan Antarnegara")

latest_year = int(selected_years[1])

comparison_df = indicator_df[
    (indicator_df["Year"] == latest_year)
].dropna(subset=["Value"])

if comparison_df.empty:
    st.warning(
        f"Tidak ada nilai tersedia untuk perbandingan "
        f"pada tahun {latest_year}."
    )
else:
    fig_bar = px.bar(
        comparison_df.sort_values(
            "Value", ascending=False
        ),
        x="Country",
        y="Value",
        color="Country",
        log_y=use_log_scale,
        title=(
            f"Perbandingan {indicators[selected_indicator]} "
            f"pada Tahun {latest_year}"
        ),
        labels={
            "Country": "Negara",
            "Value": indicators[selected_indicator]
        }
    )

    fig_bar.update_layout(
        showlegend=False,
        xaxis_tickangle=-35
    )

    st.plotly_chart(
        fig_bar,
        use_container_width=True
    )

    st.caption(
        f"Perbandingan menggunakan data tahun {latest_year}. "
        "Negara dengan nilai kosong pada tahun tersebut "
        "tidak ditampilkan dalam grafik."
    )


# ==========================================
# 9. INSIGHT OTOMATIS
# ==========================================

st.divider()

st.header("Insight Otomatis")
st.markdown(
    f"Ringkasan analisis otomatis untuk indikator **{indicators[selected_indicator]}** "
    "berdasarkan negara dan rentang tahun yang dipilih."
)

valid_df = indicator_df.dropna(subset=["Value"]).copy()

if valid_df.empty:
    st.info("Data tidak mencukupi untuk menghasilkan insight otomatis pada filter ini.")
else:
    insight_latest_year = int(valid_df["Year"].max())
    latest_data = valid_df[valid_df["Year"] == insight_latest_year]

    # Tertinggi & Terendah pada tahun terbaru yang tersedia
    top_row = latest_data.loc[latest_data["Value"].idxmax()]
    bottom_row = latest_data.loc[latest_data["Value"].idxmin()]

    # Rata-rata tahun terbaru
    avg_latest = latest_data["Value"].mean()

    # Hitung pertumbuhan antar tahun awal dan akhir per negara
    growth_list = []
    for country in valid_df["Country"].unique():
        c_data = valid_df[valid_df["Country"] == country].sort_values("Year")
        if len(c_data) >= 2:
            first_val = c_data.iloc[0]["Value"]
            last_val = c_data.iloc[-1]["Value"]
            first_yr = int(c_data.iloc[0]["Year"])
            last_yr = int(c_data.iloc[-1]["Year"])
            diff = last_val - first_val
            pct_change = ((last_val - first_val) / abs(first_val) * 100) if first_val != 0 else 0
            growth_list.append({
                "Country": country,
                "Diff": diff,
                "Pct": pct_change,
                "Period": f"{first_yr}–{last_yr}"
            })

    # Tampilkan dalam 3 kartu metrik utama
    m_col1, m_col2, m_col3 = st.columns(3)

    with m_col1:
        st.metric(
            label=f"Tertinggi ({insight_latest_year})",
            value=f"{top_row['Country']}",
            delta=f"{top_row['Value']:,.2f}"
        )

    with m_col2:
        st.metric(
            label=f"Terendah ({insight_latest_year})",
            value=f"{bottom_row['Country']}",
            delta=f"{bottom_row['Value']:,.2f}",
            delta_color="off"
        )

    with m_col3:
        st.metric(
            label=f"Rata-rata Terpilih ({insight_latest_year})",
            value=f"{avg_latest:,.2f}"
        )

    # Narasi insight berbasis data
    insights_text = [
        f"- **Posisi Tertinggi ({insight_latest_year}):** **{top_row['Country']}** mencatat nilai tertinggi sebesar **{top_row['Value']:,.2f}**, sedangkan **{bottom_row['Country']}** berada di posisi terendah dengan **{bottom_row['Value']:,.2f}**."
    ]

    if growth_list:
        growth_df = pd.DataFrame(growth_list)
        fastest_row = growth_df.loc[growth_df["Diff"].idxmax()]
        insights_text.append(
            f"- **Peningkatan Terbesar:** **{fastest_row['Country']}** mengalami kenaikan absolut tertinggi sebesar **+{fastest_row['Diff']:,.2f}** ({fastest_row['Pct']:+.1f}%) pada periode tersedia ({fastest_row['Period']})."
        )

    # Catatan kelengkapan data jika ada negara yang tidak punya data di tahun terbaru
    missing_latest = set(selected_countries) - set(latest_data["Country"].unique())
    if missing_latest:
        missing_str = ", ".join(sorted(missing_latest))
        insights_text.append(
            f"- **Catatan Kelengkapan Data:** Pada tahun **{insight_latest_year}**, data belum tersedia untuk **{missing_str}** sehingga perhitungan tahun terbaru hanya mencakup negara dengan data aktif."
        )

    st.info("\n".join(insights_text))


# ==========================================
# 10. EKSPLORASI DATA
# ==========================================

st.divider()

st.header("Eksplorasi Data")

st.markdown(
    "Tabel berikut menampilkan data berdasarkan filter "
    "negara dan tahun yang telah dipilih."
)

display_df = filtered_df[
    [
        "Country_Code",
        "Country",
        "Year",
        "Indicator",
        "Indicator_Code",
        "Value"
    ]
].sort_values(
    ["Country", "Year", "Indicator"]
)

st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True
)

csv_data = display_df.to_csv(
    index=False
).encode("utf-8-sig")

st.download_button(
    label="📥 Unduh Data CSV",
    data=csv_data,
    file_name="asean_development_filtered.csv",
    mime="text/csv"
)


# ==========================================
# 11. KETERANGAN INDIKATOR
# ==========================================

st.divider()

with st.expander("Keterangan Indikator"):
    st.markdown(
        """
        | Indikator | Keterangan | Satuan |
        |---|---|---|
        | GDP per Capita | Produk domestik bruto per penduduk | US$ |
        | GDP Growth | Pertumbuhan PDB tahunan | Persen (%) |
        | Inflation | Perubahan tingkat harga konsumen | Persen (%) |
        | Population | Jumlah penduduk | Orang |
        | Life Expectancy | Angka harapan hidup saat lahir | Tahun |
        | Internet Users | Persentase penduduk pengguna internet | Persen (%) |
        """
    )


# ==========================================
# 12. SUMBER DATA
# ==========================================

st.divider()

st.subheader("Sumber Data")

st.markdown(
    """
    Data diperoleh dari **World Bank – World Development
    Indicators (WDI)**.

    Sumber:
    https://data.worldbank.org/indicator

    Periode analisis: 2015–2024.

    Cakupan: 11 negara ASEAN.

    Nilai yang tidak tersedia dari sumber data dipertahankan
    sebagai nilai kosong dan tidak diisi menggunakan estimasi.
    """
)

st.caption(
    "ASEAN Development Insights | Data Visualization Project"
)