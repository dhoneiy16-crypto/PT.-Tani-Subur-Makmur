import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

# Konfigurasi Tema & Layout
st.set_page_config(page_title="Pabrik Benih Padi Pro", layout="wide")

# --- DATABASE SIMULATION (Session State) ---
if 'data_produksi' not in st.session_state:
    st.session_state.data_produksi = pd.DataFrame(columns=[
        'No Lot', 'Varietas', 'Berat Masuk (kg)', 'Berat Bersih (kg)', 'Rendemen (%)', 'Status QC', 'Tgl Kadaluarsa'
    ])

if 'absensi' not in st.session_state:
    st.session_state.absensi = pd.DataFrame(columns=['Tanggal', 'Nama', 'Jam', 'Output Packing (Sak)'])

# --- FUNGSI HELPER ---
def hitung_rendemen(masuk, bersih):
    if masuk > 0:
        return round((bersih / masuk) * 100, 2)
    return 0

# --- SIDEBAR ---
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/1598/1598238.png", width=100)
st.sidebar.title("Seed Production System")
menu = st.sidebar.radio("Navigasi:", ["Dashboard Dashboard", "Input & Produksi", "Gudang & Cetak Label", "Kinerja Karyawan"])

# --- MODUL 1: DASHBOARD ---
if menu == "Dashboard Dashboard":
    st.title("🚀 Dashboard Penanggung Jawab")
    
    # Statistik Utama
    c1, c2, c3, c4 = st.columns(4)
    total_masuk = st.session_state.data_produksi['Berat Masuk (kg)'].sum()
    total_jadi = st.session_state.data_produksi['Berat Bersih (kg)'].sum()
    
    c1.metric("Total Gabah Masuk", f"{total_masuk} Kg")
    c2.metric("Total Benih Jadi", f"{total_jadi} Kg")
    c3.metric("Rata-rata Rendemen", f"{hitung_rendemen(total_masuk, total_jadi)}%")
    c4.metric("Lot Menunggu QC", len(st.session_state.data_produksi[st.session_state.data_produksi['Status QC'] == 'Pending']))

    # Grafik Sederhana
    if not st.session_state.data_produksi.empty:
        st.subheader("Analisis Rendemen per Lot")
        st.line_chart(st.session_state.data_produksi.set_index('No Lot')['Rendemen (%)'])

# --- MODUL 2: INPUT & PRODUKSI ---
elif menu == "Input & Produksi":
    st.title("⚙️ Manajemen Produksi")
    
    with st.expander("➕ Tambah Data Produksi Baru", expanded=True):
        col_a, col_b = st.columns(2)
        with col_a:
            no_lot = st.text_input("Nomor Lot (Contoh: LOT-2024-001)")
            varietas = st.selectbox("Pilih Varietas", ["Inpari 32", "Ciherang", "Mekongga"])
            b_masuk = st.number_input("Berat Gabah Masuk (Kg)", min_value=0.0)
        with col_b:
            b_bersih = st.number_input("Berat Benih Bersih (Hasil Akhir Kg)", min_value=0.0)
            status_qc = st.selectbox("Status QC", ["Pending", "Lulus (Sertifikasi)", "Gagal"])
        
        if st.button("Simpan & Hitung Rendemen"):
            rendemen = hitung_rendemen(b_masuk, b_bersih)
            exp_date = (datetime.now() + timedelta(days=180)).strftime('%Y-%m-%d')
            
            new_row = {
                'No Lot': no_lot, 'Varietas': varietas, 'Berat Masuk (kg)': b_masuk, 
                'Berat Bersih (kg)': b_bersih, 'Rendemen (%)': rendemen, 
                'Status QC': status_qc, 'Tgl Kadaluarsa': exp_date
            }
            
            st.session_state.data_produksi = pd.concat([st.session_state.data_produksi, pd.DataFrame([new_row])], ignore_index=True)
            st.success(f"Data Tersimpan! Rendemen Lot ini: {rendemen}%")

# --- MODUL 3: GUDANG & CETAK LABEL ---
elif menu == "Gudang & Cetak Label":
    st.title("🏷️ Inventaris & Labeling")
    
    if st.session_state.data_produksi.empty:
        st.warning("Belum ada data stok.")
    else:
        df_lulus = st.session_state.data_produksi[st.session_state.data_produksi['Status QC'] == 'Lulus (Sertifikasi)']
        st.dataframe(df_lulus)
        
        st.divider()
        st.subheader("🖨️ Generator Label Benih")
        selected_lot = st.selectbox("Pilih Lot untuk Cetak Label:", df_lulus['No Lot'])
        
        if selected_lot:
            row = df_lulus[df_lulus['No Lot'] == selected_lot].iloc[0]
            st.code(f"""
            ==========================================
            LABEL BENIH BERSERTIFIKAT
            ==========================================
            Varietas    : {row['Varietas']}
            No. Lot     : {row['No Lot']}
            Berat Bersih: 5 Kg
            Tgl Exp     : {row['Tgl Kadaluarsa']}
            Daya Tumbuh : 90% (Standar BPSB)
            ==========================================
            """, language="text")
            st.button("Print Label (Simulasi)")

# --- MODUL 4: KINERJA KARYAWAN ---
elif menu == "Kinerja Karyawan":
    st.title("👤 Absensi & Produktivitas")
    
    col1, col2 = st.columns([1, 2])
    with col1:
        st.subheader("Input Kerja Harian")
        nama = st.text_input("Nama Karyawan")
        output = st.number_input("Hasil Packing (Jumlah Sak)", min_value=0)
        if st.button("Catat Kinerja"):
            now = datetime.now()
            new_absensi = {
                'Tanggal': now.strftime('%Y-%m-%d'),
                'Nama': nama,
                'Jam': now.strftime('%H:%M'),
                'Output Packing (Sak)': output
            }
            st.session_state.absensi = pd.concat([st.session_state.absensi, pd.DataFrame([new_absensi])], ignore_index=True)
            st.success("Kinerja berhasil dicatat!")

    with col2:
        st.subheader("Ranking Produktivitas")
        st.table(st.session_state.absensi)