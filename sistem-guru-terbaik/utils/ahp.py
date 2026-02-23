# utils/ahp.py

import numpy as np
import pandas as pd

# Bobot AHP yang sudah ditetapkan
BOBOT_AHP = np.array([
    0.221, 0.129, 0.096, 0.079, 0.061, 0.054, 0.047, 0.042,
    0.050, 0.035, 0.030, 0.031, 0.047, 0.035, 0.024, 0.019
])

def hitung_skor_ahp(df, feature_cols):
    """
    Menghitung skor AHP untuk setiap guru
    """
    X = df[feature_cols].values
    skor = X.dot(BOBOT_AHP)
    return skor

def hitung_ahp_semua_guru(df, feature_cols):
    """
    Menghitung skor AHP untuk semua guru
    """
    df_all = df.copy()
    skor = hitung_skor_ahp(df_all, feature_cols)
    df_all['Skor_AHP'] = skor
    df_all = df_all.sort_values('Skor_AHP', ascending=False).reset_index(drop=True)
    df_all['Ranking'] = df_all.index + 1
    return df_all

def kategorikan_kinerja(skor):
    """
    Mengkategorikan kinerja berdasarkan skor
    """
    if skor >= 85:
        return 'Sangat Baik'
    elif skor >= 70:
        return 'Baik'
    elif skor >= 55:
        return 'Cukup'
    else:
        return 'Perlu Pembinaan'

def hitung_indeks_kinerja(df):
    """
    Menghitung indeks kinerja (0-100)
    """
    if len(df) == 0:
        return df
    
    min_skor = df['Skor_AHP'].min()
    max_skor = df['Skor_AHP'].max()
    
    if max_skor == min_skor:
        df['Indeks_Kinerja'] = 100
    else:
        df['Indeks_Kinerja'] = ((df['Skor_AHP'] - min_skor) / (max_skor - min_skor)) * 100
    
    df['Indeks_Kinerja'] = df['Indeks_Kinerja'].round(2)
    return df

def hitung_kompetensi_per_guru(df):
    """
    Menghitung nilai per kompetensi
    """
    kompetensi = {
        'Pedagogik': ['K1', 'K2', 'K3', 'K4'],
        'Profesional': ['K5', 'K6', 'K7', 'K8'],
        'Sosial': ['K9', 'K10', 'K11', 'K12'],
        'Kepribadian': ['K13', 'K14', 'K15', 'K16']
    }
    
    df_komp = df[['Nama']].copy()  # Ambil hanya kolom Nama dulu
    
    for nama, kriteria in kompetensi.items():
        # 🔧 Pastikan semua kriteria ada di dataframe
        available = [k for k in kriteria if k in df.columns]
        if len(available) > 0:
            df_komp[nama] = df[available].mean(axis=1).round(2)
        else:
            df_komp[nama] = 0
    
    return df_komp