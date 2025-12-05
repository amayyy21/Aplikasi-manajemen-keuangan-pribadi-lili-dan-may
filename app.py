# app.py

```python
import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime

# ================= DATABASE =================
def init_db():
    conn = sqlite3.connect("data.db")
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS transaksi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tanggal TEXT,
            kategori TEXT,
            jumlah REAL,
            keterangan TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS tugas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            judul TEXT,
            deadline TEXT,
            status TEXT
        )
    """)

    conn.commit()
    return conn

conn = init_db()

# ================= HEADER =================
st.set_page_config(page_title="Gen Z Finance App", page_icon="💸", layout="wide")
st.title("💸 Gen Z Money & Task Manager — Menabung & Mencatat Transaksi Harian")

menu = st.sidebar.selectbox("Menu", ["Dashboard", "Transaksi", "Tugas", "Export Data"])

# ================= DASHBOARD =================
if menu == "Dashboard":
    st.subheader("📊 Ringkasan Keuangan")

    df = pd.read_sql_query("SELECT * FROM transaksi", conn)

    if df.empty:
        st.info("Belum ada transaksi.")
    else:
        total_pengeluaran = df[df['jumlah'] < 0]['jumlah'].sum()
        total_pemasukan = df[df['jumlah'] > 0]['jumlah'].sum()

        col1, col2 = st.columns(2)
        col1.metric("Total Pemasukan", f"Rp {total_pemasukan:,.0f}")
        col2.metric("Total Pengeluaran", f"Rp {total_pengeluaran:,.0f}")

        st.bar_chart(df['jumlah'])


# ================= TRANSAKSI =================    
if menu == "Transaksi":
    st.subheader("📝 Tambah Transaksi Harian")

    tanggal = st.date_input("Tanggal", datetime.now())
    kategori = st.selectbox("Kategori", ["Pemasukan", "Pengeluaran"])
    jumlah = st.number_input("Jumlah (Rp)", step=1000)
    keterangan = st.text_input("Keterangan")

    if st.button("Simpan"):
        jml = jumlah if kategori == "Pemasukan" else -jumlah
        conn.execute("INSERT INTO transaksi (tanggal, kategori, jumlah, keterangan) VALUES (?,?,?,?)", 
                     (str(tanggal), kategori, jml, keterangan))
        conn.commit()
        st.success("Transaksi berhasil ditambahkan!")

    st.subheader("📋 Riwayat Transaksi")
    df = pd.read_sql_query("SELECT * FROM transaksi", conn)
    st.dataframe(df)


# ================= TUGAS =================
if menu == "Tugas":
    st.subheader("📚 Task Planner Mahasiswa")

    judul = st.text_input("Judul Tugas")
    deadline = st.date_input("Deadline")
    status = st.selectbox("Status", ["Belum", "Proses", "Selesai"])

    if st.button("Tambah Tugas"):
        conn.execute("INSERT INTO tugas (judul, deadline, status) VALUES (?,?,?)", 
                     (judul, str(deadline), status))
        conn.commit()
        st.success("Tugas ditambahkan!")

    st.subheader("📘 Daftar Tugas")
    df = pd.read_sql_query("SELECT * FROM tugas", conn)
    st.dataframe(df)


# ================= EXPORT =================
if menu == "Export Data":
    st.subheader("💾 Export ke CSV")

    df_transaksi = pd.read_sql_query("SELECT * FROM transaksi", conn)
    df_tugas = pd.read_sql_query("SELECT * FROM tugas", conn)

    st.download_button(
        label="Download Transaksi CSV",
        data=df_transaksi.to_csv(index=False),
        file_name="transaksi.csv",
        mime="text/csv"
    )

    st.download_button(
        label="Download Tugas CSV",
        data=df_tugas.to_csv(index=False),
        file_name="tugas.csv",
        mime="text/csv"
    )
```

