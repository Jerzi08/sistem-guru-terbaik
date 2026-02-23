# app.py

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import sys
import os

# Setup path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import modul internal
from utils.data_processor import (
    load_data, validate_data, preprocess_data, 
    get_feature_columns, hitung_kompetensi
)
from utils.naive_bayes import (
    train_naive_bayes, evaluate_model, get_classification_results
)
from utils.ahp import (
    BOBOT_AHP, hitung_ahp_semua_guru, hitung_skor_ahp,
    kategorikan_kinerja, hitung_indeks_kinerja, hitung_kompetensi_per_guru
)

# Import halaman
from pages import dashboard

# Konfigurasi halaman
st.set_page_config(
    page_title="Sistem Cerdas Pemilihan Guru Terbaik",
    page_icon="🏆",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load custom CSS
def load_css():
    css_file = os.path.join(os.path.dirname(__file__), 'assets', 'css', 'style.css')
    if os.path.exists(css_file):
        with open(css_file) as f:
            st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

load_css()

# Session state initialization
if 'data_loaded' not in st.session_state:
    st.session_state.data_loaded = False
    st.session_state.df = None
    st.session_state.df_layak = None
    st.session_state.df_all_ahp = None
    st.session_state.df_kompetensi = None
    st.session_state.metrics = None

# Header
st.markdown("""
    <div class="main-header">
        <h1>🏆 Sistem Cerdas Pemilihan Guru Terbaik</h1>
        <p>Hybrid Sequential: Naive Bayes + AHP</p>
    </div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("""
        <div style="text-align: center; margin-bottom: 2rem;">
            <h3 style="color: #1f4e79;">📋 Menu Utama</h3>
        </div>
    """, unsafe_allow_html=True)
    
    menu = st.radio(
    "Pilih Menu",
    ["🏠 Dashboard", "📊 Analisis Detail", "📈 Analisis Strategis", "📊 Evaluasi Model", "📄 Dokumentasi"],
    label_visibility="collapsed"
    )
    
    st.markdown("<hr>", unsafe_allow_html=True)
    
    # Upload file
    uploaded_file = st.file_uploader(
        "📁 Upload File Excel",
        type=['xlsx', 'xls'],
        help="Format: Nama, K1-K16, Label"
    )
    
if uploaded_file is not None:
    df = load_data(uploaded_file)
    if df is not None:
        is_valid, message = validate_data(df)
        if is_valid:
            st.success("✅ Data valid!")
            
            # Proses data
            df_processed = preprocess_data(df)
            feature_cols = get_feature_columns(df_processed)
            
            # 🔧 DEBUG: Cek kolom yang ada
            st.sidebar.write("Kolom tersedia:", df_processed.columns.tolist())
            st.sidebar.write("Feature columns:", feature_cols)
            
            X = df_processed[feature_cols].values
            y = df_processed['Label_numeric'].values
            
            # Train model
            model, y_pred_cv, y_prob_cv = train_naive_bayes(X, y)
            
            # Evaluasi
            metrics = evaluate_model(y, y_pred_cv, y_prob_cv)
            
            # Hasil klasifikasi
            df_results = get_classification_results(df_processed, feature_cols, model)
            
            # 🔧 PASTIKAN df_results punya kolom K1-K16
            # Gabungkan kembali dengan data asli
            df_results = df_results.merge(
                df_processed[['Nama'] + feature_cols],
                on='Nama',
                how='left'
            )
            
            # Filter guru terpilih
            df_layak = df_results[df_results['Prediksi'] == 'Terpilih'].copy()
            
            # Hitung AHP untuk semua guru
            df_all_ahp = hitung_ahp_semua_guru(df_results, feature_cols)
            
            # Hitung AHP untuk guru terpilih
            if len(df_layak) > 0:
                df_layak_ahp = df_all_ahp[df_all_ahp['Nama'].isin(df_layak['Nama'])].copy()
                df_layak_ahp = hitung_indeks_kinerja(df_layak_ahp)
                df_layak_ahp['Kategori'] = df_layak_ahp['Skor_AHP'].apply(kategorikan_kinerja)
                
                # Hitung kompetensi
                df_kompetensi = hitung_kompetensi_per_guru(df_results)
            else:
                df_layak_ahp = pd.DataFrame()
                df_kompetensi = pd.DataFrame()
            
            # 🔧 DEBUG: Cek hasil akhir
            st.sidebar.write("Kolom di df_results:", df_results.columns.tolist())
            st.sidebar.write("Kolom di df_layak:", df_layak_ahp.columns.tolist() if len(df_layak_ahp) > 0 else "Kosong")
            
            # Simpan di session state
            st.session_state.data_loaded = True
            st.session_state.df = df_results
            st.session_state.df_layak = df_layak_ahp
            st.session_state.df_all_ahp = df_all_ahp
            st.session_state.df_kompetensi = df_kompetensi
            st.session_state.metrics = metrics
            st.session_state.feature_cols = feature_cols
            st.session_state.y_true = y
            st.session_state.y_prob_cv = y_prob_cv
            st.session_state.bobot_ahp = BOBOT_AHP
            st.sidebar.success("✅ Data siap digunakan!")
    
    st.markdown("""
        <div style="margin-top: 2rem; padding: 1rem; background-color: #f8f9fa; border-radius: 10px;">
            <h4 style="color: #1f4e79;">📌 Info</h4>
            <p style="font-size: 0.9rem;">Upload file Excel dengan format:<br>
            Nama, K1-K16, Label</p>
            <p style="font-size: 0.8rem; color: #666;">Label: Terpilih / Tidak Terpilih</p>
        </div>
    """, unsafe_allow_html=True)

# Main content
if not st.session_state.data_loaded:
    st.markdown("""
        <div style="text-align: center; padding: 4rem; background: white; border-radius: 15px; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
            <h2 style="color: #1f4e79; margin-bottom: 1rem;">👋 Selamat Datang!</h2>
            <p style="font-size: 1.1rem; color: #666; margin-bottom: 2rem;">
            Silakan upload file Excel melalui sidebar untuk memulai analisis.
            </p>
            <p style="font-size: 0.9rem; color: #999;">
            Sistem akan secara otomatis melakukan klasifikasi Naive Bayes dan perangkingan AHP.
            </p>
        </div>
    """, unsafe_allow_html=True)
else:
    if menu == "🏠 Dashboard":
        from pages.dashboard import show_dashboard
        show_dashboard(
            st.session_state.df,
            st.session_state.df_layak,
            st.session_state.df_all_ahp,
            st.session_state.df_kompetensi
        )
    
    elif menu == "📊 Evaluasi Model":
        from pages.evaluasi import show_evaluasi
        # Cek apakah data sudah ada
        if 'y_true' in st.session_state and 'y_prob_cv' in st.session_state:
            show_evaluasi(
                st.session_state.metrics,
                st.session_state.y_true,
                st.session_state.y_prob_cv
            )
        else:
            st.warning("Data evaluasi tidak tersedia. Silakan upload file Excel terlebih dahulu.")
        

    elif menu == "📈 Analisis Strategis":
        from pages.strategis import show_strategis
        show_strategis(
            st.session_state.df,
            st.session_state.df_layak,
            st.session_state.df_all_ahp,
            st.session_state.feature_cols
    )
    elif menu == "📊 Analisis Detail":
        from pages.detail_guru import show_detail_guru
        if st.session_state.data_loaded:
            show_detail_guru(
                st.session_state.df,
                st.session_state.df_layak,
                st.session_state.df_kompetensi,
                st.session_state.feature_cols,
                st.session_state.bobot_ahp
            )
        else:
                st.warning("⚠️ Silakan upload file Excel terlebih dahulu")
    elif menu == "📈 Analisis Strategis":
        st.info("🚧 Halaman Analisis Strategis sedang dalam pengembangan")
    elif menu == "📄 Dokumentasi":
        st.markdown("""
            <div style="background: white; padding: 2rem; border-radius: 15px;">
                <h3 style="color: #1f4e79;">📚 Dokumentasi Sistem</h3>
                <p>Sistem ini menggunakan pendekatan hybrid sequential:</p>
                <ul>
                    <li><strong>Tahap 1:</strong> Naive Bayes untuk klasifikasi awal</li>
                    <li><strong>Tahap 2:</strong> AHP untuk perangkingan akhir</li>
                </ul>
                <h4 style="color: #1f4e79; margin-top: 2rem;">📊 Metrik Evaluasi</h4>
            </div>
        """, unsafe_allow_html=True)