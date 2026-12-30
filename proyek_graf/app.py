import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(
    page_title="Dashboard TPK Hotel Bintang (2025-2026)",
    layout="wide"
)

# 1. Baca data bersih CSV dari kelompok
@st.cache_data
def load_data():
   return pd.read_csv("proyek_graf/tpk_hotel_bintang_clean.csv")

df = load_data()

# Urutan bulan untuk grafik tren
bulan_order = [
    'Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni',
    'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember'
]

# 2. Header Dashboard
st.title("Dashboard Tingkat Penghunian Kamar (TPK) Hotel Bintang")
st.caption("Sumber Data: Badan Pusat Statistik (BPS) • Periode 2025–2026 • Universitas Dian Nusantara")

# 3. Sidebar Filter Interaktif
st.sidebar.header("Filter Interaktif")
tahun_list = sorted(df['tahun'].unique())
pilih_tahun = st.sidebar.multiselect("Pilih Tahun", tahun_list, default=tahun_list)

prov_list = sorted(df['provinsi'].unique())
pilih_prov = st.sidebar.multiselect("Pilih Provinsi", prov_list, default=prov_list)

# Terapkan filter
df_filtered = df[(df['tahun'].isin(pilih_tahun)) & (df['provinsi'].isin(pilih_prov))]

if df_filtered.empty:
    st.warning("Tidak ada data yang dipilih. Silakan pilih minimal 1 tahun dan 1 provinsi.")
    st.stop()

# 4. Kartu KPI (Metrics)
col1, col2, col3, col4 = st.columns(4)
avg_tpk = df_filtered['tpk_persen'].mean()
max_row = df_filtered.loc[df_filtered['tpk_persen'].idxmax()]
min_row = df_filtered.loc[df_filtered['tpk_persen'].idxmin()]
jml_prov = df_filtered['provinsi'].nunique()

col1.metric("Rata-Rata TPK", f"{avg_tpk:.2f}%")
col2.metric("TPK Tertinggi", f"{max_row['tpk_persen']:.2f}%", f"{max_row['provinsi']} ({max_row['bulan']} {max_row['tahun']})")
col3.metric("TPK Terendah", f"{min_row['tpk_persen']:.2f}%", f"{min_row['provinsi']} ({min_row['bulan']} {min_row['tahun']})")
col4.metric("Jumlah Provinsi", f"{jml_prov}")

st.divider()

# 5. Baris Grafik 1: Line Chart & Pie Chart
c_left, c_right = st.columns([2, 1])

with c_left:
    st.subheader("Tren Bulanan TPK Hotel Bintang")
    tren = df_filtered.groupby(['tahun', 'bulan_angka', 'bulan'])['tpk_persen'].mean().reset_index()
    fig1, ax1 = plt.subplots(figsize=(9, 4))
    for thn in sorted(tren['tahun'].unique()):
        sub = tren[tren['tahun'] == thn]
        ax1.plot(sub['bulan_angka'], sub['tpk_persen'], marker='o', linewidth=2, label=str(thn))
    ax1.set_xticks(range(1, 13))
    ax1.set_xticklabels([b[:3] for b in bulan_order])
    ax1.set_ylabel("Rata-Rata TPK (%)")
    ax1.set_xlabel("Bulan")
    ax1.grid(True, linestyle='--', alpha=0.5)
    ax1.legend(title="Tahun")
    st.pyplot(fig1)

with c_right:
    st.subheader("Komposisi Kategori TPK")
    avg_prov = df_filtered.groupby('provinsi')['tpk_persen'].mean().reset_index()
    def kategori(v):
        if v >= 50: return 'Tinggi (>=50%)'
        elif v >= 35: return 'Sedang (35-49%)'
        else: return 'Rendah (<35%)'
    avg_prov['kategori'] = avg_prov['tpk_persen'].apply(kategori)
    komp = avg_prov['kategori'].value_counts()
    fig2, ax2 = plt.subplots(figsize=(5, 4))
    ax2.pie(komp.values, labels=komp.index, autopct='%1.1f%%', startangle=140, colors=['#4299e1', '#48bb78', '#ed8936'])
    st.pyplot(fig2)

st.divider()

# 6. Baris Grafik 2: Bar Chart & Boxplot
c_left2, c_right2 = st.columns(2)

with c_left2:
    st.subheader("Top 10 Provinsi dengan TPK Tertinggi")
    top10 = avg_prov.sort_values('tpk_persen', ascending=False).head(10).sort_values('tpk_persen')
    fig3, ax3 = plt.subplots(figsize=(8, 4.5))
    ax3.barh(top10['provinsi'], top10['tpk_persen'], color='#2b6cb0')
    ax3.set_xlabel("Rata-Rata TPK (%)")
    ax3.grid(axis='x', linestyle='--', alpha=0.5)
    st.pyplot(fig3)

with c_right2:
    st.subheader("Distribusi Sebaran TPK (Boxplot)")
    fig4, ax4 = plt.subplots(figsize=(8, 4.5))
    sns.boxplot(data=df_filtered, x='tahun', y='tpk_persen', palette='Blues', ax=ax4)
    ax4.set_ylabel("TPK (%)")
    ax4.set_xlabel("Tahun")
    ax4.grid(axis='y', linestyle='--', alpha=0.5)
    st.pyplot(fig4)

st.divider()

# 6b. Grafik 5: Scatter Plot Perbandingan 2025 vs 2026 (Jan–Okt)
st.subheader("Hubungan Rata-Rata TPK Jan–Okt: 2025 vs 2026 per Provinsi")
df_jan_okt = df[
    (df['bulan_angka'] <= 10) &
    (df['tahun'].isin([2025, 2026])) &
    (df['provinsi'].isin(pilih_prov))
]
pivot_tpk = df_jan_okt.pivot_table(
    index='provinsi',
    columns='tahun',
    values='tpk_persen',
    aggfunc='mean'
).dropna()

if 2025 in pivot_tpk.columns and 2026 in pivot_tpk.columns and not pivot_tpk.empty:
    fig5, ax5 = plt.subplots(figsize=(6, 4))
    ax5.scatter(pivot_tpk[2025], pivot_tpk[2026], alpha=0.8, s=40, color='#3182ce')
    min_val = min(pivot_tpk[2025].min(), pivot_tpk[2026].min()) - 2
    max_val = max(pivot_tpk[2025].max(), pivot_tpk[2026].max()) + 2
    ax5.plot([min_val, max_val], [min_val, max_val], color='red', linestyle='--', linewidth=1.2, label='Garis Kesetaraan (2025 = 2026)')
    ax5.set_xlabel("Rata-Rata TPK Jan–Okt 2025 (%)")
    ax5.set_ylabel("Rata-Rata TPK Jan–Okt 2026 (%)")
    ax5.grid(True, linestyle='--', alpha=0.5)
    ax5.legend()

    col_kiri, col_tengah, col_kanan = st.columns([1, 2, 1])
    with col_tengah:
        st.pyplot(fig5)
else:
    st.info("Data tahun 2025 dan 2026 belum lengkap untuk provinsi yang dipilih.")

st.divider()

# 7. Tabel Data Interaktif
st.subheader("Tabel Data TPK Hotel Bintang")
st.dataframe(df_filtered[['provinsi', 'tahun', 'bulan', 'tpk_persen']].reset_index(drop=True), use_container_width=True)
