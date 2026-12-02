import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="SIM-PETANI | Harga Cabai",
    page_icon="🌶️",
    layout="wide"
)

CITIES = [
    "Kota Gunung Sitoli",
    "Kota Medan",
    "Kota Padang Sidempuan",
    "Kota Pematang Siantar",
    "Kota Sibolga"
]
TABLE = "harga_cabai_pusat"

st.markdown("""
<style>
.stApp {background:#FDF8F6;color:#3a1517}
[data-testid="stSidebar"] {background:#8E0A0E}
[data-testid="stSidebar"] * {color:white}
h1,h2,h3 {color:#8E0A0E}
div[data-testid="stMetric"] {
 background:white;border:1px solid #E8C4C1;
 border-radius:13px;padding:14px
}
</style>
""", unsafe_allow_html=True)


def get_connection():
    return psycopg2.connect(st.secrets["DATABASE_URL"])


@st.cache_data(ttl=60)
def load_data():
    conn = get_connection()
    try:
        return pd.read_sql_query("""
            SELECT id, tanggal, kabupaten_kota,
                   komoditas, harga, updated_at
            FROM public.harga_cabai_pusat
            WHERE komoditas = 'Cabai merah besar'
            ORDER BY tanggal, kabupaten_kota
        """, conn)
    finally:
        conn.close()


def save_new(date, city, price):
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO public.harga_cabai_pusat
                    (tanggal, kabupaten_kota, komoditas, harga, updated_at)
                    VALUES (%s, %s, %s, %s, CURRENT_TIMESTAMP)
                """, (date, city, "Cabai merah besar", price))
    finally:
        conn.close()
    load_data.clear()


def update_data(record_id, date, city, price):
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE public.harga_cabai_pusat
                    SET tanggal=%s,
                        kabupaten_kota=%s,
                        harga=%s,
                        updated_at=CURRENT_TIMESTAMP
                    WHERE id=%s
                """, (date, city, price, record_id))
    finally:
        conn.close()
    load_data.clear()


def delete_data(record_id):
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("""
                    DELETE FROM public.harga_cabai_pusat
                    WHERE id=%s
                """, (record_id,))
    finally:
        conn.close()
    load_data.clear()


def rupiah(value):
    return "Rp " + f"{int(round(value)):,.0f}".replace(",", ".")


def percent(value):
    return f"{value * 100:+.1f}%".replace(".", ",")


# Ambil data dari Neon
try:
    data = load_data()
except Exception as e:
    st.error("Gagal menghubungkan dashboard ke Neon.")
    st.code(str(e))
    st.stop()

if data.empty:
    st.warning("Belum ada data harga yang tersedia.")
    st.stop()

data["tanggal"] = pd.to_datetime(data["tanggal"])
data["harga"] = pd.to_numeric(data["harga"])

# LOGIN ADMIN
with st.sidebar:
    st.markdown("## 🌶️ HARGA CABAI")
    st.markdown("Merah Besar | Sumatera Utara")
    st.markdown("---")

    st.markdown("### Login Pengelola")
    password = st.text_input("Password admin", type="password")

    if password:
        if password == st.secrets["ADMIN_PASSWORD"]:
            st.session_state["admin"] = True
        else:
            st.session_state["admin"] = False
            st.error("Password salah.")

    is_admin = st.session_state.get("admin", False)

    st.markdown("---")
    selected_city = st.selectbox("Pilih Kota", CITIES)

    period_name = st.selectbox(
        "Pilih Periode",
        ["4 Minggu Terakhir", "8 Minggu Terakhir",
         "12 Minggu Terakhir", "16 Minggu Terakhir",
         "26 Minggu Terakhir", "Semua Periode"]
    )

    compare_city = st.selectbox(
        "Bandingkan dengan", CITIES + ["Rata-rata 5 Kota"],
        index=5
    )

# Bentuk data menjadi tabel tanggal x kota
df = data.pivot_table(
    index="tanggal",
    columns="kabupaten_kota",
    values="harga",
    aggfunc="mean"
).sort_index()

for city in CITIES:
    if city not in df.columns:
        df[city] = float("nan")

df = df[CITIES]
df["Rata-rata 5 Kota"] = df[CITIES].mean(axis=1)

if df[selected_city].dropna().empty:
    st.error("Data untuk kota ini belum tersedia.")
    st.stop()

period_count = {
    "4 Minggu Terakhir": 4,
    "8 Minggu Terakhir": 8,
    "12 Minggu Terakhir": 12,
    "16 Minggu Terakhir": 16,
    "26 Minggu Terakhir": 26,
    "Semua Periode": len(df)
}[period_name]

selected = df[selected_city].dropna()
period_values = selected.tail(period_count)
latest = float(selected.iloc[-1])
previous = float(selected.iloc[-2]) if len(selected) > 1 else latest
change = latest / previous - 1 if previous else 0
average = float(period_values.mean())
minimum = float(period_values.min())
maximum = float(period_values.max())

reference = average
lower = reference * 0.97
upper = reference * 1.03

# HEADER
st.title("Dashboard Harga Cabai Merah Besar")
st.caption("Informasi harga pasar tradisional tingkat kabupaten/kota di Sumatera Utara")
st.markdown("---")

# KPI
a, b, c, d = st.columns(4)
a.metric("Harga Terkini", rupiah(latest) + "/kg",
         selected.index[-1].strftime("%d %b %Y"))
b.metric("Perubahan Mingguan", percent(change))
c.metric("Rata-rata Periode", rupiah(average) + "/kg")
d.metric("Harga Acuan", rupiah(reference) + "/kg")

st.info(
    f"Harga terbaru {selected_city}: **{rupiah(latest)}/kg**. "
    f"Perubahan dibanding data sebelumnya: **{percent(change)}**. "
    f"Rentang penawaran acuan: **{rupiah(lower)}–{rupiah(upper)}/kg**."
)

# GRAFIK TREN
st.subheader("Tren Harga Mingguan")

trend = df[[selected_city, compare_city]].tail(period_count).dropna(how="all")

fig = go.Figure()
fig.add_trace(go.Scatter(
    x=trend.index, y=trend[selected_city],
    mode="lines+markers", name=selected_city,
    line=dict(color="#B10F0F", width=3)
))
fig.add_trace(go.Scatter(
    x=trend.index, y=trend[compare_city],
    mode="lines+markers", name=compare_city,
    line=dict(color="#F66B65", width=2)
))
fig.update_layout(
    height=350, paper_bgcolor="white",
    plot_bgcolor="white", yaxis_title="Harga (Rp/kg)",
    hovermode="x unified"
)
st.plotly_chart(fig, use_container_width=True)

# PERBANDINGAN KOTA
st.subheader("Perbandingan Harga Antar Kota")

comparison = pd.DataFrame({
    "Kota": CITIES,
    "Harga terkini": [df[c].dropna().iloc[-1] if df[c].notna().any() else 0 for c in CITIES],
    "Rata-rata periode": [
        df[c].dropna().tail(period_count).mean() if df[c].notna().any() else 0
        for c in CITIES
    ]
})

fig2 = px.bar(
    comparison, x="Harga terkini", y="Kota",
    orientation="h", color="Harga terkini",
    color_continuous_scale=["#F66B65", "#8E0A0E"]
)
fig2.update_layout(height=350)
st.plotly_chart(fig2, use_container_width=True)

# PERUBAHAN MINGGUAN
st.subheader("Perubahan Harga Mingguan (%)")
weekly = selected.pct_change().tail(period_count) * 100
fig3 = px.bar(
    x=weekly.index, y=weekly.values,
    labels={"x": "Tanggal", "y": "Perubahan (%)"}
)
fig3.update_layout(height=300)
st.plotly_chart(fig3, use_container_width=True)

# RATA-RATA BULANAN
st.subheader("Rata-rata Harga per Bulan")
monthly = df[[selected_city, "Rata-rata 5 Kota"]].resample("MS").mean()
monthly = monthly.reset_index().melt(
    id_vars="tanggal", var_name="Seri", value_name="Harga"
)
fig4 = px.bar(
    monthly, x="tanggal", y="Harga",
    color="Seri", barmode="group"
)
fig4.update_layout(height=300)
st.plotly_chart(fig4, use_container_width=True)

# KALKULATOR PENAWARAN
st.subheader("Kalkulator Penawaran")
volume = st.number_input("Volume (kg)", min_value=0, value=1000, step=100)
x, y = st.columns(2)
x.metric("Harga cepat laku", rupiah(lower) + "/kg")
y.metric("Harga maksimal", rupiah(upper) + "/kg")
st.info(f"Nilai pada harga acuan: **{rupiah(volume * reference)}**")

# RINGKASAN SEMUA KOTA
st.subheader("Ringkasan Harga Semua Kota")
summary = comparison.copy()
summary["Perubahan mingguan"] = [
    percent(
        (df[c].dropna().iloc[-1] / df[c].dropna().iloc[-2] - 1)
        if len(df[c].dropna()) > 1 and df[c].dropna().iloc[-2] != 0
        else 0
    ) for c in CITIES
]
st.dataframe(summary, use_container_width=True, hide_index=True)

# ==================================================
# MENU PENGELOLAAN DATA - KHUSUS ADMIN
# ==================================================
st.markdown("---")
st.header("Kelola Data Harga Cabai")

if not is_admin:
    st.warning("Login sebagai admin untuk menambah, mengedit, atau menghapus data.")
else:
    tab1, tab2, tab3 = st.tabs([
        "Tambah Data", "Edit Data", "Hapus Data"
    ])

    with tab1:
        st.subheader("Tambah Harga Terbaru")
        with st.form("form_tambah"):
            new_date = st.date_input("Tanggal")
            new_city = st.selectbox("Wilayah", CITIES, key="new_city")
            new_price = st.number_input(
                "Harga (Rp/kg)", min_value=1, value=40000, step=500
            )
            submit = st.form_submit_button("Simpan Data")

            if submit:
                try:
                    save_new(new_date, new_city, new_price)
                    st.success("Data berhasil disimpan!")
                    st.rerun()
                except Exception as e:
                    st.error("Data gagal disimpan. Periksa apakah tanggal dan wilayah sudah pernah dimasukkan.")
                    st.code(str(e))

    with tab2:
        st.subheader("Edit Data Harga")
        records = data.sort_values("tanggal", ascending=False)
        options = records["id"].tolist()

        selected_id = st.selectbox(
            "Pilih data yang ingin diedit",
            options,
            format_func=lambda x: (
                f"ID {x} | "
                f"{records.loc[records.id == x, 'kabupaten_kota'].iloc[0]} | "
                f"{records.loc[records.id == x, 'tanggal'].iloc[0].date()} | "
                f"{rupiah(records.loc[records.id == x, 'harga'].iloc[0])}"
            )
        )

        record = records.loc[records.id == selected_id].iloc[0]

        with st.form("form_edit"):
            edit_date = st.date_input(
                "Tanggal baru", value=record["tanggal"].date()
            )
            edit_city = st.selectbox(
                "Wilayah baru", CITIES,
                index=CITIES.index(record["kabupaten_kota"])
            )
            edit_price = st.number_input(
                "Harga baru (Rp/kg)",
                min_value=1,
                value=int(record["harga"]),
                step=500
            )
            update = st.form_submit_button("Simpan Perubahan")

            if update:
                try:
                    update_data(
                        selected_id, edit_date, edit_city, edit_price
                    )
                    st.success("Data berhasil diperbarui!")
                    st.rerun()
                except Exception as e:
                    st.error("Gagal memperbarui data.")
                    st.code(str(e))

    with tab3:
        st.subheader("Hapus Data Harga")
        records = data.sort_values("tanggal", ascending=False)
        delete_id = st.selectbox(
            "Pilih data yang ingin dihapus",
            records["id"].tolist(),
            format_func=lambda x: (
                f"ID {x} | "
                f"{records.loc[records.id == x, 'kabupaten_kota'].iloc[0]} | "
                f"{records.loc[records.id == x, 'tanggal'].iloc[0].date()}"
            )
        )

        st.warning("Data yang dihapus tidak dapat dikembalikan melalui dashboard.")
        confirm = st.checkbox("Saya yakin ingin menghapus data ini.")

        if st.button("Hapus Data", disabled=not confirm):
            try:
                delete_data(delete_id)
                st.success("Data berhasil dihapus.")
                st.rerun()
            except Exception as e:
                st.error("Gagal menghapus data.")
                st.code(str(e))

st.caption(
    "Sumber data: Neon Database – harga_cabai_pusat. "
    "Komoditas: Cabai merah besar. Satuan: Rp/kg."
)
