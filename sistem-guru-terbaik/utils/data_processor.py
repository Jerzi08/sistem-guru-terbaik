# utils/data_processor.py

import pandas as pd
import numpy as np

def load_data(uploaded_file):
    """
    Memuat data dari file Excel yang diupload
    """
    try:
        df = pd.read_excel(uploaded_file)
        return df
    except Exception as e:
        return None

def validate_data(df):
    """
    Validasi struktur data
    """
    required_columns = ['Nama'] + [f'K{i}' for i in range(1, 17)] + ['Label']
    
    # Cek kolom yang diperlukan
    missing_columns = [col for col in required_columns if col not in df.columns]
    
    if missing_columns:
        return False, f"Kolom yang hilang: {', '.join(missing_columns)}"
    
    # Cek nilai Label
    valid_labels = ['Terpilih', 'Tidak Terpilih']
    invalid_labels = [label for label in df['Label'].unique() if label not in valid_labels]
    
    if invalid_labels:
        return False, f"Label tidak valid: {', '.join(invalid_labels)}"
    
    # Cek rentang nilai (0-100)
    for i in range(1, 17):
        col = f'K{i}'
        if ((df[col] < 0) | (df[col] > 100)).any():
            return False, f"Nilai pada kolom {col} harus antara 0-100"
    
    return True, "Data valid"

def preprocess_data(df):
    """
    Pra-pemrosesan data
    """
    df_processed = df.copy()
    
    # Konversi label ke numerik
    df_processed['Label_numeric'] = df_processed['Label'].map({
        'Terpilih': 1,
        'Tidak Terpilih': 0
    })
    
    return df_processed

def get_feature_columns(df):
    """
    Mendapatkan kolom fitur (K1-K16)
    """
    return [f'K{i}' for i in range(1, 17)]

    # 🔧 Cek apakah kolom ada di dataframe
    available_cols = [col for col in feature_cols if col in df.columns]

    if len(available_cols) != 16:
        # Jika tidak lengkap, coba cari kolom lain
        st.warning(f"Hanya ditemukan {len(available_cols)} kolom kriteria: {available_cols}")
    
    return available_cols

def hitung_kompetensi(df):
    """
    Menghitung skor 4 kompetensi utama
    """
    kompetensi = {
        'Pedagogik': ['K1', 'K2', 'K3', 'K4'],
        'Profesional': ['K5', 'K6', 'K7', 'K8'],
        'Sosial': ['K9', 'K10', 'K11', 'K12'],
        'Kepribadian': ['K13', 'K14', 'K15', 'K16']
    }
    
    df_kompetensi = df.copy()
    
    for nama, kriteria in kompetensi.items():
        df_kompetensi[nama] = df[kriteria].mean(axis=1).round(2)
    
    return df_kompetensi