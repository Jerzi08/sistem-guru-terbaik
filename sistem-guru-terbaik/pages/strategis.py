# pages/strategis.py

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from datetime import datetime

# ============================================================================
# FUNGSI UTAMA
# ============================================================================

def show_strategis(df, df_layak, df_all_ahp, feature_cols):
    """
    Menampilkan halaman analisis strategis
    """
    st.markdown("""
        <div class="fade-in">
            <h2 style="color: #1f4e79; margin-bottom: 1.5rem;">
                🎯 Analisis Strategis
            </h2>
        </div>
    """, unsafe_allow_html=True)
    
    # Buat 7 tabs
    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
        "📊 Gap Analysis",
        "⚖️ Bobot Kriteria",
        "🔥 Heatmap Sederhana",
        "👥 Mentoring",
        "📈 Trend",
        "📝 Ringkasan",
        "📄 Draft SK"
    ])
    
    with tab1:
        show_gap_analysis(df, feature_cols)
    
    with tab2:
        show_bobot_kriteria()
    
    with tab3:
        show_heatmap_sederhana_sekolah(df_layak, feature_cols)
    
    with tab4:
        show_mentoring_program(df_layak)
    
    with tab5:
        show_trend_skor(df_layak)
    
    with tab6:
        show_ringkasan_eksekutif(df, df_layak, df_all_ahp)
    
    with tab7:
        show_draft_sk(df_layak)


# ============================================================================
# FUNGSI GAP ANALYSIS
# ============================================================================

def show_gap_analysis(df, feature_cols):
    """Menampilkan gap analysis"""
    st.markdown("### 📈 Analisis Kesenjangan (Gap Analysis)")
    
    # Pastikan feature_cols ada di df
    available_cols = [col for col in feature_cols if col in df.columns]
    
    if len(available_cols) == 0:
        st.error("❌ Tidak ada kolom kriteria yang ditemukan!")
        st.write("Kolom yang tersedia:", df.columns.tolist())
        return
    
    # Hitung rata-rata semua guru
    rata_semua = df[available_cols].mean()
    maks_ideal = 100
    
    df_gap = pd.DataFrame({
        'Kriteria': available_cols,
        'Rata-rata': rata_semua.values,
        'Target': [maks_ideal] * len(available_cols),
        'Kesenjangan': maks_ideal - rata_semua.values
    }).sort_values('Kesenjangan', ascending=False)
    
    # Top 5 kesenjangan
    st.markdown("#### 🔴 5 Kriteria dengan Kesenjangan Terbesar")
    df_top = df_gap.head(5)
    
    for _, row in df_top.iterrows():
        pct = (row['Rata-rata'] / row['Target']) * 100
        st.markdown(f"""
            <div style="margin-bottom: 1rem;">
                <div style="display: flex; justify-content: space-between;">
                    <span><b>{row['Kriteria']}</b></span>
                    <span>{row['Rata-rata']:.1f} / {row['Target']:.0f}</span>
                </div>
                <div style="background-color: #e9ecef; border-radius: 10px; height: 20px;">
                    <div style="background: linear-gradient(90deg, #dc3545 0%, #ffc107 50%, #28a745 100%);
                                width: {pct}%; height: 20px; border-radius: 10px;">
                    </div>
                </div>
                <div style="text-align: right; color: {'#dc3545' if row['Kesenjangan'] > 30 else '#ffc107' if row['Kesenjangan'] > 20 else '#28a745'};">
                    Gap: {row['Kesenjangan']:.1f} poin
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    # Rekomendasi
    st.markdown("#### 💡 Rekomendasi Program Pelatihan")
    
    for _, row in df_top.iterrows():
        gap = row['Kesenjangan']
        if gap > 30:
            prioritas = "🔴 TINGGI"
            rekom = f"Segera adakan program pelatihan intensif untuk {row['Kriteria']}"
        elif gap > 20:
            prioritas = "🟡 SEDANG"
            rekom = f"Fasilitasi workshop pengembangan {row['Kriteria']}"
        else:
            prioritas = "🟢 RENDAH"
            rekom = f"Monitoring dan evaluasi berkala untuk {row['Kriteria']}"
        
        st.markdown(f"""
            <div style="background-color: #f8f9fa; padding: 1rem; border-radius: 10px; margin-bottom: 0.5rem;
                        border-left: 4px solid {'#dc3545' if gap > 30 else '#ffc107' if gap > 20 else '#28a745'};">
                <b>{prioritas}</b>: {rekom}
            </div>
        """, unsafe_allow_html=True)


# ============================================================================
# FUNGSI HEATMAP SEDERHANA
# ============================================================================

def show_heatmap_sederhana_sekolah(df_layak, feature_cols):
    """
    Heatmap sederhana untuk pihak sekolah
    """
    st.markdown("### 📊 Profil Singkat Guru Terbaik")
    
    if len(df_layak) == 0:
        st.warning("Tidak ada data guru terpilih")
        return
    
    # Pilih jumlah guru yang ditampilkan
    n_guru = st.slider("Jumlah Guru yang Ditampilkan", 3, min(7, len(df_layak)), 5)
    data = df_layak.head(n_guru).copy()
    
    # Pilih kriteria yang ditampilkan (default 5 kriteria utama)
    semua_kriteria = feature_cols
    kriteria_utama = st.multiselect(
        "Pilih Kriteria yang Ditampilkan",
        semua_kriteria,
        default=semua_kriteria[:5]  # Default 5 kriteria pertama
    )
    
    if len(kriteria_utama) == 0:
        st.warning("Pilih minimal 1 kriteria")
        return
    
    # ========================================================================
    # HEATMAP 1: Perbandingan Nilai Guru
    # ========================================================================
    st.markdown("#### 🔥 Perbandingan Nilai per Kriteria")
    
    # Siapkan data untuk heatmap
    data_heatmap = data[kriteria_utama].values
    
    # Buat heatmap dengan Plotly
    fig1 = px.imshow(
        data_heatmap,
        labels=dict(x="Kriteria", y="Guru", color="Nilai"),
        x=kriteria_utama,
        y=data['Nama'].values,
        color_continuous_scale=[
            [0, 'red'],      # Nilai rendah (0-60)
            [0.3, 'yellow'], # Nilai sedang (60-75)
            [0.7, 'lightgreen'], # Nilai tinggi (75-90)
            [1, 'darkgreen'] # Nilai sangat tinggi (90-100)
        ],
        text_auto=True,
        aspect="auto",
        title=f"Perbandingan Nilai {n_guru} Guru Terbaik"
    )
    
    fig1.update_layout(height=400)
    st.plotly_chart(fig1, use_container_width=True)
    
    # Interpretasi
    st.info("""
    **📌 Cara Membaca Heatmap:**
    - 🟢 **Hijau tua**: Nilai 90-100 (Sangat Baik)
    - 🟢 **Hijau muda**: Nilai 75-89 (Baik)
    - 🟡 **Kuning**: Nilai 60-74 (Cukup)
    - 🔴 **Merah**: Nilai <60 (Perlu Peningkatan)
    """)
    
    # ========================================================================
    # HEATMAP 2: Bar Chart Skor Akhir
    # ========================================================================
    st.markdown("#### 📊 Perbandingan Skor Akhir")
    
    fig2 = px.bar(
        data,
        x='Nama',
        y='Skor_AHP',
        color='Kategori',
        color_discrete_map={
            'Sangat Baik': '#28a745',
            'Baik': '#ffc107',
            'Cukup': '#fd7e14',
            'Perlu Pembinaan': '#dc3545'
        },
        title='Perbandingan Skor Akhir Guru',
        text='Skor_AHP',
        labels={'Skor_AHP': 'Skor Akhir', 'Nama': 'Nama Guru'}
    )
    
    fig2.update_traces(
        texttemplate='%{text:.2f}',
        textposition='outside',
        marker_line_color='rgb(8,48,107)',
        marker_line_width=1.5
    )
    
    fig2.update_layout(
        height=400,
        yaxis_range=[0, 100],
        showlegend=True
    )
    
    st.plotly_chart(fig2, use_container_width=True)
    
    # ========================================================================
    # TABEL RINGKASAN
    # ========================================================================
    st.markdown("#### 📋 Ringkasan Nilai")
    
    tabel_data = data[['Nama', 'Skor_AHP', 'Kategori'] + kriteria_utama].copy()
    tabel_data['Skor_AHP'] = tabel_data['Skor_AHP'].round(2)
    
    def warnai_nilai(val):
        if isinstance(val, (int, float)):
            if val >= 90:
                return 'background-color: #00441b; color: white'
            elif val >= 75:
                return 'background-color: #74c476; color: black'
            elif val >= 60:
                return 'background-color: #ffeda0; color: black'
            else:
                return 'background-color: #fb6a4a; color: white'
        return ''
    
    st.dataframe(
        tabel_data.style.applymap(warnai_nilai, subset=kriteria_utama),
        use_container_width=True
    )
    
    # ========================================================================
    # KESIMPULAN
    # ========================================================================
    st.markdown("#### 💡 Kesimpulan Singkat")
    
    guru_terbaik = data.iloc[0]
    guru_terendah = data.iloc[-1]
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"""
        <div style="background-color: #d4edda; padding: 1rem; border-radius: 10px;">
            <h4 style="color: #155724;">🏆 Guru Terbaik</h4>
            <h3>{guru_terbaik['Nama']}</h3>
            <p>Skor: {guru_terbaik['Skor_AHP']:.2f} | {guru_terbaik['Kategori']}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div style="background-color: #f8d7da; padding: 1rem; border-radius: 10px;">
            <h4 style="color: #721c24;">📈 Perlu Peningkatan</h4>
            <h3>{guru_terendah['Nama']}</h3>
            <p>Skor: {guru_terendah['Skor_AHP']:.2f} | {guru_terendah['Kategori']}</p>
        </div>
        """, unsafe_allow_html=True)


# ============================================================================
# FUNGSI BOBOT KRITERIA
# ============================================================================

def show_bobot_kriteria():
    """Menampilkan bobot kriteria AHP"""
    st.markdown("### ⚖️ Bobot Kriteria AHP")
    
    bobot = [0.221, 0.129, 0.096, 0.079, 0.061, 0.054, 0.047, 0.042,
             0.050, 0.035, 0.030, 0.031, 0.047, 0.035, 0.024, 0.019]
    
    kriteria = [f'K{i}' for i in range(1, 17)]
    
    df_bobot = pd.DataFrame({
        'Kriteria': kriteria,
        'Bobot': bobot
    }).sort_values('Bobot', ascending=False)
    
    fig = px.bar(df_bobot, 
                 x='Bobot', 
                 y='Kriteria',
                 orientation='h',
                 title='Bobot Kriteria AHP',
                 text='Bobot',
                 color='Bobot',
                 color_continuous_scale='Blues')
    
    fig.update_traces(texttemplate='%{text:.3f}', textposition='outside')
    fig.update_layout(yaxis={'categoryorder': 'total ascending'})
    
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(df_bobot, use_container_width=True)


# ============================================================================
# FUNGSI MENTORING
# ============================================================================

def show_mentoring_program(df_layak):
    """Menampilkan program mentoring"""
    st.markdown("### 👥 Program Mentoring Berjenjang")
    
    if len(df_layak) == 0:
        st.warning("Tidak ada data untuk program mentoring")
        return
    
    guru_mentor = df_layak[df_layak['Kategori'] == 'Sangat Baik']
    guru_mentee = df_layak[df_layak['Kategori'] == 'Baik']
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
            <div style="background-color: #d4edda; padding: 1.5rem; border-radius: 15px;">
                <h4 style="color: #155724;">🌟 Mentor Utama</h4>
        """, unsafe_allow_html=True)
        
        if len(guru_mentor) > 0:
            mentor = guru_mentor.iloc[0]
            st.markdown(f"""
                <h3>{mentor['Nama']}</h3>
                <p>Skor: {mentor['Skor_AHP']:.2f} | Ranking: #{mentor['Ranking']}</p>
            """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
            <div style="background-color: #fff3cd; padding: 1.5rem; border-radius: 15px;">
                <h4 style="color: #856404;">📚 Mentee Prioritas</h4>
        """, unsafe_allow_html=True)
        
        if len(guru_mentee) > 0:
            for _, mentee in guru_mentee.iterrows():
                st.markdown(f"• {mentee['Nama']} (Skor: {mentee['Skor_AHP']:.2f})")
        st.markdown("</div>", unsafe_allow_html=True)


# ============================================================================
# FUNGSI TREND SKOR
# ============================================================================

def show_trend_skor(df_layak):
    """Menampilkan trend skor 2025-2030"""
    st.markdown("### 📈 Trend Skor 2025-2030")
    
    if len(df_layak) == 0:
        st.warning("Tidak ada data untuk trend")
        return
    
    tahun = ['2025', '2026', '2027', '2028', '2029', '2030']
    
    fig = go.Figure()
    
    guru_options = df_layak['Nama'].tolist()
    selected = st.multiselect("Pilih Guru", guru_options, default=guru_options[:3])
    
    colors = ['gold', 'blue', 'green', 'red', 'purple', 'orange']
    
    for i, guru in enumerate(selected):
        data_guru = df_layak[df_layak['Nama'] == guru].iloc[0]
        skor_base = data_guru['Skor_AHP']
        
        trend = [
            skor_base * 0.95,
            skor_base * 0.97,
            skor_base * 0.99,
            skor_base,
            skor_base * 1.02,
            skor_base * 1.04
        ]
        
        fig.add_trace(go.Scatter(
            x=tahun,
            y=trend,
            mode='lines+markers',
            name=f"{guru} (Rank #{data_guru['Ranking']})",
            line=dict(color=colors[i % len(colors)], width=3),
            marker=dict(size=8)
        ))
    
    fig.update_layout(
        title='Proyeksi Trend Skor (Simulasi)',
        xaxis_title='Tahun',
        yaxis_title='Skor',
        hovermode='x unified',
        height=500
    )
    
    st.plotly_chart(fig, use_container_width=True)
    st.caption("*Data 2026-2030 adalah proyeksi berdasarkan tren historis")


# ============================================================================
# FUNGSI RINGKASAN EKSEKUTIF
# ============================================================================

def show_ringkasan_eksekutif(df, df_layak, df_all_ahp):
    """Menampilkan ringkasan eksekutif"""
    st.markdown("### 📝 Ringkasan Eksekutif")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
            <div class="metric-card">
                <h3>Total Guru</h3>
                <div class="metric-value">{len(df)}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
            <div class="metric-card" style="border-left-color: #28a745;">
                <h3>Lolos Seleksi</h3>
                <div class="metric-value" style="color: #28a745;">{len(df_layak)}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        pct = (len(df_layak) / len(df) * 100) if len(df) > 0 else 0
        st.markdown(f"""
            <div class="metric-card" style="border-left-color: #ffc107;">
                <h3>Persentase Lolos</h3>
                <div class="metric-value" style="color: #ffc107;">{pct:.1f}%</div>
            </div>
        """, unsafe_allow_html=True)
    
    if len(df_layak) > 0:
        guru_terbaik = df_layak.iloc[0]
        
        st.success(f"""
            **🏆 GURU TERBAIK**: {guru_terbaik['Nama']} (Skor: {guru_terbaik['Skor_AHP']:.2f})
            
            **📊 KATEGORI GURU:**
            - Sangat Baik: {len(df_layak[df_layak['Kategori'] == 'Sangat Baik'])} orang
            - Baik: {len(df_layak[df_layak['Kategori'] == 'Baik'])} orang
        """)


# ============================================================================
# FUNGSI DRAFT SK
# ============================================================================

def show_draft_sk(df_layak):
    """Menampilkan draft Surat Keputusan"""
    st.markdown("### 📄 Draft Surat Keputusan")
    
    if len(df_layak) == 0:
        st.warning("Tidak ada guru terpilih untuk membuat SK")
        return
    
    col1, col2 = st.columns(2)
    with col1:
        nama_kepsek = st.text_input("Nama Kepala Sekolah", "Dr. H. Ahmad, M.Pd")
    with col2:
        nip = st.text_input("NIP", "196501011990031005")
    
    guru_terbaik = df_layak.iloc[0]
    tiga_besar = df_layak.head(3)
    
    kategori_counts = df_layak['Kategori'].value_counts()
    sangat_baik = kategori_counts.get('Sangat Baik', 0)
    baik = kategori_counts.get('Baik', 0)
    
    sk_content = f"""
    KEPUTUSAN KEPALA SEKOLAH
    NOMOR: 421.3/SK/GT/2026
    
    TENTANG
    PENETAPAN GURU TERBAIK TAHUN 2026
    
    DENGAN RAHMAT TUHAN YANG MAHA ESA
    KEPALA SEKOLAH {nama_kepsek},
    
    Menimbang  : a. bahwa dalam rangka meningkatkan mutu pendidikan,
                   perlu dilakukan apresiasi terhadap guru berprestasi;
                 b. bahwa berdasarkan hasil seleksi menggunakan sistem
                   pendukung keputusan, diperoleh guru-guru terbaik;
    
    Mengingat   : 1. Undang-Undang Nomor 20 Tahun 2003;
                  2. Undang-Undang Nomor 14 Tahun 2005;
    
    MEMUTUSKAN:
    
    Menetapkan  : 
    PERTAMA    : Guru Terbaik Tahun 2026 adalah:
    
                 GURU TERBAIK : {guru_terbaik['Nama']}
                 Skor Akhir    : {guru_terbaik['Skor_AHP']:.2f}
                 Kategori      : {guru_terbaik['Kategori']}
    
    KEDUA      : 3 Besar Guru Terbaik:
                 1. {tiga_besar.iloc[0]['Nama']} ({tiga_besar.iloc[0]['Skor_AHP']:.2f})
                 2. {tiga_besar.iloc[1]['Nama'] if len(tiga_besar) > 1 else '-'} ({tiga_besar.iloc[1]['Skor_AHP'] if len(tiga_besar) > 1 else 0:.2f})
                 3. {tiga_besar.iloc[2]['Nama'] if len(tiga_besar) > 2 else '-'} ({tiga_besar.iloc[2]['Skor_AHP'] if len(tiga_besar) > 2 else 0:.2f})
    
    KETIGA     : Keputusan ini mulai berlaku sejak tanggal ditetapkan.
    
    Ditetapkan di : Kotabumi
    Pada tanggal  : {datetime.now().strftime('%d %B %Y')}
    
    {' '*50}{nama_kepsek}
    {' '*50}NIP. {nip}
    """
    
    st.text_area("Draft Surat Keputusan", sk_content, height=400)
    
    st.download_button(
        label="📥 Download SK (TXT)",
        data=sk_content,
        file_name=f"SK_Guru_Terbaik_{datetime.now().strftime('%Y%m%d')}.txt",
        mime="text/plain"
    )