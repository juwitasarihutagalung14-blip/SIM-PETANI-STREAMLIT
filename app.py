import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import timedelta

# ============================================================
# SIM-PETANI | Dashboard Harga Cabai Merah Besar Sumatera Utara
# Data awal mengikuti website GitHub Pages yang diberikan.
# Sumber pada website: BASIS DATA BU JUNITA.
# Satuan data mentah: Rp ribu/kg, dikalikan 1.000 menjadi Rp/kg.
# ============================================================

st.set_page_config(
    page_title="SIM-PETANI | Harga Cabai Merah Besar",
    page_icon="🌶️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Nuansa merah maroon sesuai desain yang dipilih
st.markdown("""
<style>
:root { --maroon:#8E0A0E; --red:#B10F0F; --coral:#F66B65; --pink:#FBD5D5; }
.stApp { background:#FDF8F6; color:#3a1517; }
[data-testid="stSidebar"] { background:#8E0A0E; }
[data-testid="stSidebar"] * { color:white !important; }
[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background:white; color:#8E0A0E;
}
[data-testid="stSidebar"] [data-baseweb="select"] input { color:#8E0A0E !important; }
h1, h2, h3 { color:#8E0A0E; }
div[data-testid="stMetric"] {
    background: white; border:1px solid #E8C4C1;
    border-radius:13px; padding:14px 16px;
    box-shadow:0 1px 5px rgba(142,10,14,.08);
}
div[data-testid="stMetricLabel"] { color:#8E0A0E; }
div[data-testid="stMetricValue"] { color:#B10F0F; }
.panel {
    background:white; border:1px solid #E8C4C1; border-radius:13px;
    padding:15px 18px; margin:7px 0 13px 0;
    box-shadow:0 1px 5px rgba(142,10,14,.08);
}
.insight {
    background:#FBD5D5; border-left:5px solid #F66B65;
    border-radius:9px; padding:14px 17px; color:#3a1517;
}
.small-note { color:#8E0A0E; font-size:12px; font-style:italic; }
.sidebar-title { font-size:25px; font-weight:800; line-height:1.1; }
.sidebar-sub { font-size:13px; opacity:.85; margin-bottom:18px; }
hr { border-color:#B10F0F; }
</style>
""", unsafe_allow_html=True)

# Data sumber: nilai dalam Rp ribu/kg, mingguan Senin 01/12/2025 s.d. 27/07/2026
RAW = {
    "Kota Gunung Sitoli": "193,75 100 77,5 72,25 60 67,5 40 42,5 35 36,25 43,75 43,75 45 37,5 32,5 33,75 36,25 30 30 31,25 26,25 35 40 41,25 38,75 42,5 43,75 43,75 51,25 53,75 56,25 52,5 42,5 40 56,25",
    "Kota Medan": "90 52,6 49,9 37,8 29,2 29,3 22,9 22,9 29,6 32,4 37,7 37,5 32,6 26,2 25,2 39,1 35,7 20,8 21,8 21,2 29,1 36,8 33,3 30,4 31,5 64,3 39,9 36,8 44,3 45,1 47,6 36,1 29,2 36,5 44,4",
    "Kota Padang Sidempuan": "87,5 65 66,5 56 45 46,5 33,5 29 25 41 40 47 47,5 40 30 29 30 25 26 25 26 27,5 30 35 35 37,5 40 39 40 46,5 50 45 40 36 40",
    "Kota Pematang Siantar": "61,75 61,75 58,75 50 35,75 34 27,25 23 25,75 37,5 37,75 39 39,5 22,75 20,75 33,75 28 19,5 18 18,25 26,5 31 33,25 31,5 30,5 42,25 39 35,25 41,5 38,25 43 34,5 35 29 40,75",
    "Kota Sibolga": "245 57,5 58,25 41,5 33 33 23,25 21 21,25 28,5 40,25 39,25 40 22,75 22,75 31,5 36 20 19,75 16,5 25,5 27,75 33,25 32,5 28,25 37 33,5 38,5 47,5 46,25 46,5 35 36,25 35,5 48,5",
}
FACTOR = 1000
CITY_DATA = {
    city: [float(v.replace(",", ".")) * FACTOR for v in values.split()]
    for city, values in RAW.items()
}
DATES = pd.date_range("2025-12-01", periods=35, freq="7D")
CITIES = list(CITY_DATA.keys())
AVERAGE_LABEL = "Rata-rata 5 Kota"

def rupiah(value):
    return "Rp " + f"{int(round(value)):,.0f}".replace(",", ".") 

def percent(value):
    sign = "+" if value >= 0 else "-"
    return sign + f"{abs(value)*100:.1f}".replace(".", ",") + "%"

def average_series():
    return np.mean(np.array([CITY_DATA[c] for c in CITIES]), axis=0)

df = pd.DataFrame(CITY_DATA, index=DATES)
df.index.name = "Tanggal"
df[AVERAGE_LABEL] = average_series()

# Sidebar
with st.sidebar:
    st.markdown('<div class="sidebar-title">🌶️ HARGA CABAI</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-sub">Merah Besar | Sumatera Utara</div>', unsafe_allow_html=True)
    st.markdown("---")
    st.caption("DATA TERAKHIR")
    st.markdown(f"### {DATES[-1].strftime('%d %b %Y')}")
    st.caption(f"{len(DATES)} minggu data tersedia")
    st.markdown("---")
    selected_city = st.selectbox("PILIH PASAR (KOTA)", CITIES, index=CITIES.index("Kota Medan"))
    period_name = st.selectbox(
        "PILIH PERIODE",
        ["4 Minggu Terakhir", "8 Minggu Terakhir", "12 Minggu Terakhir",
         "16 Minggu Terakhir", "26 Minggu Terakhir", "Semua Periode"],
        index=2
    )
    compare_city = st.selectbox("BANDINGKAN DENGAN", CITIES + [AVERAGE_LABEL], index=len(CITIES))
    basis = st.selectbox("BASIS HARGA ACUAN", [
        "Harga Terkini", "Rata-rata Periode", "Rata-rata 4 Minggu Terakhir"
    ])
    tolerance = st.selectbox("TOLERANSI PENAWARAN (±)", [0, .01, .02, .03, .05, .07, .10], index=3)
    st.markdown("---")
    st.markdown("**INFO PASAR (TERKINI)**")
    latest_by_city = df.iloc[-1][CITIES].sort_values(ascending=False)
    st.caption("Kota harga tertinggi")
    st.markdown(f"**{latest_by_city.index[0]}**")
    st.caption("Kota harga terendah")
    st.markdown(f"**{latest_by_city.index[-1]}**")
    st.caption("Rentang data")
    st.markdown(f"**{DATES[0].strftime('%d %b %Y')} – {DATES[-1].strftime('%d %b %Y')}**")
    st.markdown("---")
    st.markdown(
        '<div class="small-note">Sumber: BASIS DATA BU JUNITA – harga cabai merah besar pasar tradisional tingkat kab/kota, Sumatera Utara (mingguan). Data awal dalam Rp ribu/kg, dikonversi ke Rp/kg (×1.000).</div>',
        unsafe_allow_html=True
    )

period_count = {
    "4 Minggu Terakhir": 4, "8 Minggu Terakhir": 8,
    "12 Minggu Terakhir": 12, "16 Minggu Terakhir": 16,
    "26 Minggu Terakhir": 26, "Semua Periode": len(DATES)
}[period_name]
start_idx = len(DATES) - period_count
selected = df[selected_city]
comparison = df[compare_city]
period_values = selected.iloc[start_idx:]
latest = float(selected.iloc[-1])
previous = float(selected.iloc[-2])
weekly_change = latest / previous - 1 if previous else 0
period_average = float(period_values.mean())
period_min = float(period_values.min())
period_max = float(period_values.max())
last_four_avg = float(selected.iloc[-4:].mean())
reference = latest if basis == "Harga Terkini" else period_average if basis == "Rata-rata Periode" else last_four_avg
lower_price = reference * (1 - tolerance)
upper_price = reference * (1 + tolerance)
volume = 1000

# Header
st.markdown("# Dashboard Harga Cabai Merah Besar")
st.markdown(
    f"<div style='color:#AC2623;font-style:italic;margin-top:-10px'>"
    f"Informasi harga pasar tradisional tingkat kabupaten/kota di Sumatera Utara"
    f"</div>", unsafe_allow_html=True
)
st.markdown("---")

# KPI cards
k1, k2, k3, k4 = st.columns(4)
k1.metric("Harga Terkini (Rp/kg)", rupiah(latest), f"{DATES[-1].strftime('%d %b %Y')}")
k2.metric("Perubahan vs Minggu Lalu", percent(weekly_change), "dibanding minggu sebelumnya")
k3.metric("Rata-rata Periode (Rp/kg)", rupiah(period_average), f"Min {rupiah(period_min)}")
k4.metric("Rekomendasi Harga Acuan", rupiah(reference), f"Rentang ±{tolerance*100:.0f}%")

# Insight
change_word = "naik" if weekly_change >= 0 else "turun"
four_week_change = latest / float(selected.iloc[-5]) - 1 if len(selected) >= 5 else 0
trend = "Naik" if four_week_change > .02 else "Turun" if four_week_change < -.02 else "Stabil"
z_score = (latest - period_average) / float(period_values.std(ddof=1)) if len(period_values) > 1 and period_values.std(ddof=1) else 0
position = "di atas kisaran normal" if z_score > 1 else "di bawah kisaran normal" if z_score < -1 else "dalam kisaran normal"
if z_score > 1:
    advice = "Harga berada di atas kisaran normal periode ini. Pemasok dapat mempertimbangkan penawaran pada harga pasar atau sedikit di bawahnya agar lebih kompetitif."
elif z_score < -1:
    advice = "Harga berada di bawah kisaran normal periode ini. Bandingkan dengan rata-rata periode sebelum menentukan waktu dan harga penawaran."
else:
    advice = f"Harga masih {position}. Rentang penawaran berdasarkan toleransi yang dipilih adalah {rupiah(lower_price)}–{rupiah(upper_price)}/kg."
st.markdown(
    f"<div class='insight'><b>Analisis singkat:</b> {selected_city} pada "
    f"{DATES[-1].strftime('%d %B %Y')} tercatat {rupiah(latest)}/kg, "
    f"{change_word} {percent(abs(weekly_change))} dibanding minggu lalu. "
    f"Tren empat minggu terakhir cenderung {trend.lower()}. {advice}</div>",
    unsafe_allow_html=True
)

# Main charts
left, right = st.columns([1.35, 1])
with left:
    st.markdown("<div class='panel'><h3>Tren Harga Mingguan</h3>", unsafe_allow_html=True)
    trend_df = df.iloc[start_idx:][[selected_city, compare_city]].reset_index()
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=trend_df["Tanggal"], y=trend_df[selected_city], mode="lines+markers",
        name=selected_city, line=dict(color="#B10F0F", width=3)
    ))
    fig.add_trace(go.Scatter(
        x=trend_df["Tanggal"], y=trend_df[compare_city], mode="lines",
        name=compare_city, line=dict(color="#F66B65", width=2)
    ))
    fig.update_layout(
        height=330, margin=dict(l=5,r=5,t=10,b=5),
        paper_bgcolor="white", plot_bgcolor="white",
        yaxis_title="Harga (Rp/kg)", legend=dict(orientation="h", y=1.12),
        font=dict(color="#5A282A"), hovermode="x unified"
    )
    fig.update_yaxes(tickformat=",.0f", gridcolor="#F0DCDA")
    fig.update_xaxes(gridcolor="#F8EEEE")
    st.plotly_chart(fig, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with right:
    st.markdown("<div class='panel'><h3>Perbandingan Harga Antar Kota</h3>", unsafe_allow_html=True)
    comparison_rows = pd.DataFrame({
        "Kota": CITIES,
        "Harga terkini": [df[c].iloc[-1] for c in CITIES],
        "Rata-rata periode": [df[c].iloc[start_idx:].mean() for c in CITIES],
    }).sort_values("Harga terkini", ascending=True)
    fig2 = go.Figure()
    fig2.add_trace(go.Bar(
        y=comparison_rows["Kota"].str.replace("Kota ", "", regex=False),
        x=comparison_rows["Harga terkini"], orientation="h",
        name="Harga terkini", marker_color="#B10F0F"
    ))
    fig2.add_trace(go.Bar(
        y=comparison_rows["Kota"].str.replace("Kota ", "", regex=False),
        x=comparison_rows["Rata-rata periode"], orientation="h",
        name="Rata-rata periode", marker_color="#F66B65"
    ))
    fig2.update_layout(
        barmode="group", height=330, margin=dict(l=5,r=5,t=10,b=5),
        paper_bgcolor="white", plot_bgcolor="white",
        xaxis_title="Harga (Rp/kg)", legend=dict(orientation="h", y=1.12),
        font=dict(color="#5A282A")
    )
    fig2.update_xaxes(tickformat=",.0f", gridcolor="#F0DCDA")
    st.plotly_chart(fig2, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

# Weekly percentage changes and monthly averages
left2, right2 = st.columns(2)
with left2:
    st.markdown("<div class='panel'><h3>Perubahan Harga Mingguan (%)</h3>", unsafe_allow_html=True)
    weekly_pct = selected.pct_change().iloc[start_idx:] * 100
    colors = ["#2E9E4F" if x >= 0 else "#C62828" for x in weekly_pct.fillna(0)]
    fig3 = go.Figure(go.Bar(x=weekly_pct.index, y=weekly_pct.values, marker_color=colors))
    fig3.add_hline(y=0, line_color="#8E0A0E")
    fig3.update_layout(height=300, margin=dict(l=5,r=5,t=10,b=5),
                       paper_bgcolor="white", plot_bgcolor="white",
                       yaxis_title="Perubahan (%)", font=dict(color="#5A282A"))
    fig3.update_yaxes(gridcolor="#F0DCDA")
    st.plotly_chart(fig3, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with right2:
    st.markdown("<div class='panel'><h3>Rata-rata Harga per Bulan</h3>", unsafe_allow_html=True)
    monthly = df[[selected_city, AVERAGE_LABEL]].resample("MS").mean().dropna().reset_index()
    monthly_long = monthly.melt(id_vars="Tanggal", var_name="Seri", value_name="Harga")
    fig4 = px.bar(monthly_long, x="Tanggal", y="Harga", color="Seri", barmode="group",
                  color_discrete_map={selected_city:"#B10F0F", AVERAGE_LABEL:"#F66B65"})
    fig4.update_layout(height=300, margin=dict(l=5,r=5,t=10,b=5),
                       paper_bgcolor="white", plot_bgcolor="white",
                       yaxis_title="Harga (Rp/kg)", font=dict(color="#5A282A"))
    fig4.update_yaxes(tickformat=",.0f", gridcolor="#F0DCDA")
    st.plotly_chart(fig4, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

# Offer calculator
st.markdown("## Kalkulator Penawaran")
calc1, calc2, calc3 = st.columns([1,1,1])
with calc1:
    volume = st.number_input("Volume (kg)", min_value=0, value=1000, step=100)
with calc2:
    st.metric("Harga cepat laku", rupiah(lower_price) + "/kg")
with calc3:
    st.metric("Harga maksimal", rupiah(upper_price) + "/kg")
st.info(
    f"Pasar acuan: **{selected_city}** · Basis: **{basis}** · "
    f"Harga acuan: **{rupiah(reference)}/kg** · "
    f"Nilai pada harga acuan untuk {volume:,.0f} kg: **{rupiah(volume*reference)}** · "
    f"Selisih pada batas bawah: **{rupiah(volume*(reference-lower_price))}**."
)

# Data table
st.markdown("## Ringkasan Harga Semua Kota")
summary_rows = []
for city in CITIES:
    series = df[city]
    city_period = series.iloc[start_idx:]
    current = float(series.iloc[-1])
    prev = float(series.iloc[-2])
    change = current / prev - 1 if prev else 0
    four_change = current / float(series.iloc[-5]) - 1
    summary_rows.append({
        "Kota / Pasar": city,
        "Harga terkini (Rp/kg)": round(current),
        "Perubahan mingguan": percent(change),
        "Rata-rata periode (Rp/kg)": round(float(city_period.mean())),
        "Terendah (Rp/kg)": round(float(city_period.min())),
        "Tertinggi (Rp/kg)": round(float(city_period.max())),
        "vs Kota terpilih": percent(current/latest-1),
        "Tren 4 minggu": "Naik" if four_change > .02 else "Turun" if four_change < -.02 else "Stabil",
    })
summary = pd.DataFrame(summary_rows)
st.dataframe(
    summary.style.format({
        "Harga terkini (Rp/kg)": "{:,.0f}",
        "Rata-rata periode (Rp/kg)": "{:,.0f}",
        "Terendah (Rp/kg)": "{:,.0f}",
        "Tertinggi (Rp/kg)": "{:,.0f}",
    }),
    use_container_width=True, hide_index=True
)

st.markdown(
    "<div class='small-note'>Catatan: Δ mingguan merupakan perubahan dibanding minggu sebelumnya. "
    "Baris data dihitung dari data mingguan yang tersedia pada file website awal. "
    "Data terakhir pada file sumber adalah 27 Juli 2026; dashboard ini belum tersambung otomatis ke Neon.</div>",
    unsafe_allow_html=True
)
