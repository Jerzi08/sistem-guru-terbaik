# pages/detail_guru.py

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import numpy as np

def show_detail_guru(df, df_layak, df_kompetensi, feature_cols, bobot_ahp):
    """
    Menampilkan halaman analisis detail per guru
    """
    st.markdown("""
        <div class="fade-in">
            <h2 style="color: #1f4e79; margin-bottom: 1.5rem;">
                🔍 Analisis Detail Guru
            </h2>
        </div>
    """, unsafe_allow_html=True)
    
    # ========================================================================
    # PILIH GURU
    # ========================================================================
    semua_guru = df['Nama'].tolist()
    guru_terpilih = df_layak['Nama'].tolist() if len(df_layak) > 0 else []
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        guru_pilih = st.selectbox(
            "👤 Pilih Guru",
            semua_guru,
            format_func=lambda x: f"{x} {'⭐' if x in guru_terpilih else '○'}"
        )
    
    # Ambil data guru
    data_guru = df[df['Nama'] == guru_pilih].iloc[0]
    
    # ========================================================================
    # STATUS CARD
    # ========================================================================
    status = data_guru['Prediksi']
    prob = data_guru['Probabilitas']
    
    col_stat1, col_stat2, col_stat3 = st.columns(3)
    
    with col_stat1:
        st.markdown(f"""
            <div class="metric-card">
                <h3>Status</h3>
                <div class="metric-value" style="color: {'#28a745' if status == 'Terpilih' else '#dc3545'};">
                    {status}
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with col_stat2:
        st.markdown(f"""
            <div class="metric-card">
                <h3>Probabilitas NB</h3>
                <div class="metric-value">{prob:.2%}</div>
            </div>
        """, unsafe_allow_html=True)
    
    # Cek apakah guru terpilih
    if guru_pilih in guru_terpilih:
        data_terpilih = df_layak[df_layak['Nama'] == guru_pilih].iloc[0]
        
        with col_stat3:
            st.markdown(f"""
                <div class="metric-card" style="border-left-color: #ffd700;">
                    <h3>Ranking AHP</h3>
                    <div class="metric-value" style="color: #ffd700;">#{data_terpilih['Ranking']}</div>
                </div>
            """, unsafe_allow_html=True)
        
        st.markdown(f"""
            <div style="background-color: #f8f9fa; padding: 1rem; border-radius: 10px; margin-bottom: 1rem;">
                <h4>📊 Skor AHP: {data_terpilih['Skor_AHP']:.2f} | Kategori: 
                <span style="background-color: {'#d4edda' if data_terpilih['Kategori'] == 'Sangat Baik' else '#fff3cd'}; 
                            padding: 0.25rem 0.75rem; border-radius: 20px;">
                    {data_terpilih['Kategori']}
                </span></h4>
            </div>
        """, unsafe_allow_html=True)
    else:
        with col_stat3:
            st.markdown(f"""
                <div class="metric-card" style="border-left-color: #6c757d;">
                    <h3>Status AHP</h3>
                    <div class="metric-value" style="color: #6c757d; font-size: 1.2rem;">Tidak Diproses</div>
                </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ========================================================================
    # TAB UNTUK ANALISIS
    # ========================================================================
    if guru_pilih in guru_terpilih:
        # GURU TERPILIH - Tampilkan analisis lengkap
        tab1, tab2, tab3, tab4 = st.tabs([
            "📡 Profil Kompetensi",
            "📊 Kontribusi Kriteria",
            "💪 Kekuatan & Kelemahan",
            "📋 Detail Nilai"
        ])
        
        with tab1:
            show_profil_kompetensi(guru_pilih, df_kompetensi, df_layak)
        
        with tab2:
            show_kontribusi_kriteria(guru_pilih, data_guru, feature_cols, bobot_ahp)
        
        with tab3:
            show_kekuatan_kelemahan(guru_pilih, data_guru, feature_cols, bobot_ahp, df_layak)
        
        with tab4:
            show_detail_nilai(guru_pilih, data_guru, feature_cols)
    
    else:
        # GURU TIDAK TERPILIH - Tampilkan analisis kelemahan
        tab1, tab2 = st.tabs([
            "📉 Analisis Kelemahan",
            "📋 Detail Nilai"
        ])
        
        with tab1:
            show_analisis_kelemahan(guru_pilih, data_guru, feature_cols, df_layak)
        
        with tab2:
            show_detail_nilai(guru_pilih, data_guru, feature_cols)


# ============================================================================
# FUNGSI UNTUK GURU TERPILIH
# ============================================================================

def show_profil_kompetensi(guru_pilih, df_kompetensi, df_layak):
    """Menampilkan profil 4 kompetensi dalam radar chart"""
    st.markdown("### 📡 Profil 4 Kompetensi Utama")
    
    if len(df_kompetensi) > 0 and guru_pilih in df_kompetensi['Nama'].values:
        data_komp = df_kompetensi[df_kompetensi['Nama'] == guru_pilih].iloc[0]
        
        kompetensi = ['Pedagogik', 'Profesional', 'Sosial', 'Kepribadian']
        nilai_komp = [data_komp[k] for k in kompetensi]
        
        # Radar chart
        fig = go.Figure()
        
        # Data guru yang dipilih
        fig.add_trace(go.Scatterpolar(
            r=nilai_komp + [nilai_komp[0]],
            theta=kompetensi + [kompetensi[0]],
            fill='toself',
            name=guru_pilih,
            line_color='gold',
            fillcolor='rgba(255, 215, 0, 0.3)'
        ))
        
        # Rata-rata guru terpilih
        if len(df_kompetensi) > 0:
            rata_komp = df_kompetensi[kompetensi].mean().values
            fig.add_trace(go.Scatterpolar(
                r=rata_komp.tolist() + [rata_komp[0]],
                theta=kompetensi + [kompetensi[0]],
                fill='toself',
                name='Rata-rata Guru Terpilih',
                line_color='blue',
                fillcolor='rgba(0, 0, 255, 0.1)'
            ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100]
                )),
            showlegend=True,
            height=500,
            title=f"Profil Kompetensi {guru_pilih} vs Rata-rata"
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Nilai detail dalam card
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
                <div style="background-color: #f8f9fa; padding: 1rem; border-radius: 10px; text-align: center;">
                    <h4 style="color: #1f4e79;">🧑‍🏫 Pedagogik</h4>
                    <h2>{data_komp['Pedagogik']:.1f}</h2>
                </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
                <div style="background-color: #f8f9fa; padding: 1rem; border-radius: 10px; text-align: center;">
                    <h4 style="color: #1f4e79;">📚 Profesional</h4>
                    <h2>{data_komp['Profesional']:.1f}</h2>
                </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
                <div style="background-color: #f8f9fa; padding: 1rem; border-radius: 10px; text-align: center;">
                    <h4 style="color: #1f4e79;">🤝 Sosial</h4>
                    <h2>{data_komp['Sosial']:.1f}</h2>
                </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
                <div style="background-color: #f8f9fa; padding: 1rem; border-radius: 10px; text-align: center;">
                    <h4 style="color: #1f4e79;">⭐ Kepribadian</h4>
                    <h2>{data_komp['Kepribadian']:.1f}</h2>
                </div>
            """, unsafe_allow_html=True)
        
        # Interpretasi
        strengths = []
        weaknesses = []
        
        for i, komp in enumerate(kompetensi):
            if nilai_komp[i] >= 85:
                strengths.append(f"✅ {komp}: {nilai_komp[i]:.1f}")
            elif nilai_komp[i] < 70:
                weaknesses.append(f"⚠️ {komp}: {nilai_komp[i]:.1f}")
        
        col_s1, col_s2 = st.columns(2)
        
        with col_s1:
            st.markdown("**💪 KEKUATAN UTAMA**")
            for s in strengths:
                st.markdown(s)
            if not strengths:
                st.markdown("Tidak ada kompetensi sangat baik")
        
        with col_s2:
            st.markdown("**📉 PERLU PENINGKATAN**")
            for w in weaknesses:
                st.markdown(w)
            if not weaknesses:
                st.markdown("Semua kompetensi sudah baik")
    
    else:
        st.warning("Data kompetensi tidak tersedia")


def show_kontribusi_kriteria(guru_pilih, data_guru, feature_cols, bobot_ahp):
    """Menampilkan kontribusi setiap kriteria terhadap skor akhir"""
    st.markdown("### 📊 Kontribusi Kriteria terhadap Skor Akhir")
    
    # Ambil nilai kriteria
    nilai_kriteria = [data_guru[k] for k in feature_cols]
    kontribusi = np.array(nilai_kriteria) * bobot_ahp
    
    df_kontribusi = pd.DataFrame({
        'Kriteria': feature_cols,
        'Nilai': nilai_kriteria,
        'Bobot': bobot_ahp,
        'Kontribusi': kontribusi,
        'Persentase': (kontribusi / kontribusi.sum()) * 100
    }).sort_values('Kontribusi', ascending=False)
    
    # Bar chart horizontal
    fig = px.bar(
        df_kontribusi.head(10),
        x='Kontribusi',
        y='Kriteria',
        orientation='h',
        title='Top 10 Kriteria dengan Kontribusi Terbesar',
        text='Kontribusi',
        color='Kontribusi',
        color_continuous_scale='Viridis'
    )
    
    fig.update_traces(texttemplate='%{text:.2f}', textposition='outside')
    fig.update_layout(
        yaxis={'categoryorder': 'total ascending'},
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Tabel kontribusi lengkap
    st.markdown("#### 📋 Tabel Kontribusi Semua Kriteria")
    st.dataframe(
        df_kontribusi[['Kriteria', 'Nilai', 'Bobot', 'Kontribusi', 'Persentase']].round(3),
        use_container_width=True
    )
    
    # Total kontribusi
    total = kontribusi.sum()
    st.info(f"**Total Skor AHP: {total:.2f}**")


def show_kekuatan_kelemahan(guru_pilih, data_guru, feature_cols, bobot_ahp, df_layak):
    """Menampilkan analisis kekuatan dan kelemahan"""
    st.markdown("### 💪 Analisis Kekuatan & Kelemahan")
    
    # Hitung kontribusi
    nilai_kriteria = [data_guru[k] for k in feature_cols]
    kontribusi = np.array(nilai_kriteria) * bobot_ahp
    
    df_kontribusi = pd.DataFrame({
        'Kriteria': feature_cols,
        'Nilai': nilai_kriteria,
        'Kontribusi': kontribusi
    }).sort_values('Kontribusi', ascending=False)
    
    # Bandingkan dengan rata-rata guru terpilih
    if len(df_layak) > 0:
        rata_terpilih = df_layak[feature_cols].mean()
        
        # KEKUATAN (Top 3 kriteria dengan nilai tertinggi)
        strengths = df_kontribusi.head(3).copy()
        strengths['Rata-rata'] = [rata_terpilih[k] for k in strengths['Kriteria']]
        strengths['Selisih'] = strengths['Nilai'] - strengths['Rata-rata']
        
        # KELEMAHAN (Bottom 3 kriteria dengan nilai terendah)
        weaknesses = df_kontribusi.tail(3).copy()
        weaknesses['Rata-rata'] = [rata_terpilih[k] for k in weaknesses['Kriteria']]
        weaknesses['Selisih'] = weaknesses['Nilai'] - weaknesses['Rata-rata']
        
        col_kuat, col_lemah = st.columns(2)
        
        with col_kuat:
            st.markdown("#### 🟢 KEKUATAN UTAMA")
            for i, row in strengths.iterrows():
                st.markdown(f"""
                    <div style="background-color: #d4edda; padding: 1rem; border-radius: 10px; margin-bottom: 0.5rem;">
                        <b>{row['Kriteria']}</b><br>
                        Nilai: {row['Nilai']:.1f} | Rata-rata: {row['Rata-rata']:.1f}
                        <br><span style="color: {'#28a745' if row['Selisih'] > 0 else '#dc3545'};">
                            {('+' if row['Selisih'] > 0 else '')}{row['Selisih']:.1f} dari rata-rata
                        </span>
                    </div>
                """, unsafe_allow_html=True)
        
        with col_lemah:
            st.markdown("#### 🔴 PERLU PENINGKATAN")
            for i, row in weaknesses.iterrows():
                st.markdown(f"""
                    <div style="background-color: #f8d7da; padding: 1rem; border-radius: 10px; margin-bottom: 0.5rem;">
                        <b>{row['Kriteria']}</b><br>
                        Nilai: {row['Nilai']:.1f} | Rata-rata: {row['Rata-rata']:.1f}
                        <br><span style="color: {'#28a745' if row['Selisih'] > 0 else '#dc3545'};">
                            {('+' if row['Selisih'] > 0 else '')}{row['Selisih']:.1f} dari rata-rata
                        </span>
                    </div>
                """, unsafe_allow_html=True)
    
    else:
        # Jika tidak ada data perbandingan
        st.markdown("#### 🟢 KEKUATAN UTAMA")
        for i, row in df_kontribusi.head(3).iterrows():
            st.markdown(f"""
                <div style="background-color: #d4edda; padding: 1rem; border-radius: 10px; margin-bottom: 0.5rem;">
                    <b>{row['Kriteria']}</b><br>
                    Nilai: {row['Nilai']:.1f} | Kontribusi: {row['Kontribusi']:.2f}
                </div>
            """, unsafe_allow_html=True)
        
        st.markdown("#### 🔴 PERLU PENINGKATAN")
        for i, row in df_kontribusi.tail(3).iterrows():
            st.markdown(f"""
                <div style="background-color: #f8d7da; padding: 1rem; border-radius: 10px; margin-bottom: 0.5rem;">
                    <b>{row['Kriteria']}</b><br>
                    Nilai: {row['Nilai']:.1f} | Kontribusi: {row['Kontribusi']:.2f}
                </div>
            """, unsafe_allow_html=True)


def show_detail_nilai(guru_pilih, data_guru, feature_cols):
    """Menampilkan detail nilai semua kriteria"""
    st.markdown("### 📋 Detail Nilai Semua Kriteria")
    
    # Siapkan data
    df_detail = pd.DataFrame({
        'Kriteria': feature_cols,
        'Nilai': [data_guru[k] for k in feature_cols]
    })
    
    # Fungsi untuk mewarnai
    def warnai_nilai(val):
        if val >= 85:
            return 'background-color: #d4edda; color: #155724'
        elif val >= 70:
            return 'background-color: #fff3cd; color: #856404'
        elif val >= 55:
            return 'background-color: #fff3cd; color: #856404'
        else:
            return 'background-color: #f8d7da; color: #721c24'
    
    # Tampilkan tabel dengan warna
    st.dataframe(
        df_detail.style.applymap(warnai_nilai, subset=['Nilai']),
        use_container_width=True
    )
    
    # Statistik ringkasan
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Nilai Tertinggi", f"{df_detail['Nilai'].max():.1f}")
    with col2:
        st.metric("Kriteria Tertinggi", df_detail.loc[df_detail['Nilai'].idxmax(), 'Kriteria'])
    with col3:
        st.metric("Nilai Terendah", f"{df_detail['Nilai'].min():.1f}")
    with col4:
        st.metric("Kriteria Terendah", df_detail.loc[df_detail['Nilai'].idxmin(), 'Kriteria'])


# ============================================================================
# FUNGSI UNTUK GURU TIDAK TERPILIH
# ============================================================================

def show_analisis_kelemahan(guru_pilih, data_guru, feature_cols, df_layak):
    """Menampilkan analisis kelemahan untuk guru tidak terpilih"""
    st.markdown("### 📉 Analisis Kelemahan")
    
    if len(df_layak) > 0:
        # Bandingkan dengan rata-rata guru terpilih
        rata_terpilih = df_layak[feature_cols].mean()
        nilai_guru = [data_guru[k] for k in feature_cols]
        selisih = np.array(nilai_guru) - rata_terpilih.values
        
        df_selisih = pd.DataFrame({
            'Kriteria': feature_cols,
            'Selisih': selisih,
            'Nilai Guru': nilai_guru,
            'Rata-rata Terpilih': rata_terpilih.values
        }).sort_values('Selisih')
        
        # Top 5 kelemahan terbesar
        st.markdown("#### 🔴 5 Kriteria dengan Selisih Terbesar (Terendah)")
        
        for i, row in df_selisih.head(5).iterrows():
            st.markdown(f"""
                <div style="background-color: #f8d7da; padding: 1rem; border-radius: 10px; margin-bottom: 0.5rem;">
                    <b>{row['Kriteria']}</b><br>
                    Nilai Guru: {row['Nilai Guru']:.1f} | Rata-rata Terpilih: {row['Rata-rata Terpilih']:.1f}
                    <br>📉 <b>Selisih: {row['Selisih']:.1f}</b> poin di bawah rata-rata
                </div>
            """, unsafe_allow_html=True)
        
        # Rekomendasi
        st.markdown("#### 💡 Rekomendasi")
        st.info("""
        **Fokus peningkatan pada kriteria-kriteria dengan selisih terbesar.**
        Rekomendasi program:
        - Ikuti program mentoring dengan guru kategori Sangat Baik
        - Fokus pada 3 kriteria dengan nilai terendah
        - Evaluasi progress setiap bulan
        """)
    
    else:
        st.warning("Tidak ada data perbandingan dengan guru terpilih")