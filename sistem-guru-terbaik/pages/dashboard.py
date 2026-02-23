# pages/dashboard.py

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

def show_dashboard(df, df_layak, df_all_ahp, df_kompetensi):
    """
    Menampilkan halaman dashboard
    """
    st.markdown("""
        <div class="fade-in">
            <h2 style="color: #1f4e79; margin-bottom: 1.5rem;">
                📊 Dashboard Keputusan
            </h2>
        </div>
    """, unsafe_allow_html=True)
    
    # Ringkasan Cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
            <div class="metric-card">
                <h3>Total Guru</h3>
                <div class="metric-value">25</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
            <div class="metric-card" style="border-left-color: #28a745;">
                <h3>Guru Terpilih</h3>
                <div class="metric-value" style="color: #28a745;">{len(df_layak)}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
            <div class="metric-card" style="border-left-color: #dc3545;">
                <h3>Guru Tidak Terpilih</h3>
                <div class="metric-value" style="color: #dc3545;">{len(df[df['Prediksi']=='Tidak Terpilih'])}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        pct = (len(df_layak) / len(df) * 100) if len(df) > 0 else 0
        st.markdown(f"""
            <div class="metric-card" style="border-left-color: #ffc107;">
                <h3>Persentase Lolos</h3>
                <div class="metric-value" style="color: #ffc107;">{pct:.1f}%</div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Tabs
    tab1, tab2, tab3 = st.tabs(["✅ Guru Terpilih", "❌ Guru Tidak Terpilih", "📊 Semua Guru"])
    
    with tab1:
        if len(df_layak) > 0:
            st.markdown("### 🏆 Peringkat Guru Terpilih")
            
            df_tampil = df_layak[['Ranking', 'Nama', 'Skor_AHP', 'Kategori']].copy()
            df_tampil['Skor_AHP'] = df_tampil['Skor_AHP'].round(2)
            
            # Tambahkan badge kategori
            def style_kategori(val):
                if val == 'Sangat Baik':
                    return 'background-color: #d4edda; color: #155724; border-radius: 20px; padding: 4px 8px;'
                elif val == 'Baik':
                    return 'background-color: #fff3cd; color: #856404; border-radius: 20px; padding: 4px 8px;'
                else:
                    return ''
            
            st.dataframe(
                df_tampil.style.applymap(style_kategori, subset=['Kategori']),
                use_container_width=True
            )
    
    with tab2:
        st.markdown("### 📊 Guru Tidak Terpilih (Probabilitas & Skor AHP)")
        st.caption("ℹ️ Perbandingan probabilitas Naive Bayes dan skor AHP")
        
        # Ambil data guru tidak terpilih
        df_tidak_nb = df[df['Prediksi'] == 'Tidak Terpilih'][['Nama', 'Label', 'Prediksi', 'Probabilitas']].copy()
        
        # Gabungkan dengan skor AHP dari df_all_ahp
        if len(df_all_ahp) > 0:
            df_tidak_ahp = df_all_ahp[df_all_ahp['Prediksi'] == 'Tidak Terpilih'][['Nama', 'Skor_AHP']].copy()
            df_tidak_gabung = df_tidak_nb.merge(df_tidak_ahp, on='Nama', how='left')
            
            # Urutkan berdasarkan skor AHP tertinggi
            df_tidak_gabung = df_tidak_gabung.sort_values('Skor_AHP', ascending=False).reset_index(drop=True)
            df_tidak_gabung['Peringkat'] = df_tidak_gabung.index + 1
            
            # Format tampilan
            df_tampil = df_tidak_gabung[['Peringkat', 'Nama', 'Skor_AHP', 'Probabilitas', 'Prediksi']].copy()
            df_tampil['Skor_AHP'] = df_tampil['Skor_AHP'].round(2)
            df_tampil['Probabilitas'] = df_tampil['Probabilitas'].apply(lambda x: f"{x:.2%}")
            
            st.dataframe(df_tampil, use_container_width=True)
            
            # Statistik
            col_t1, col_t2 = st.columns(2)
            with col_t1:
                st.metric("Rata-rata Skor AHP", f"{df_tidak_gabung['Skor_AHP'].mean():.2f}")
            with col_t2:
                st.metric("Rata-rata Probabilitas", f"{df_tidak_gabung['Probabilitas'].mean():.2%}")
        else:
            # Fallback jika data AHP belum ada
            df_tampil = df_tidak_nb.copy()
            df_tampil['Probabilitas'] = df_tampil['Probabilitas'].apply(lambda x: f"{x:.2%}")
            st.dataframe(df_tampil, use_container_width=True)
    
    with tab3:
        st.markdown("### 📋 Semua Guru (Nilai Lengkap)")
        
        if len(df_all_ahp) > 0:
            # Gabungkan data dari df dan df_all_ahp
            df_semua = df[['Nama', 'Label', 'Prediksi', 'Probabilitas']].copy()
            df_semua_ahp = df_all_ahp[['Nama', 'Skor_AHP']].copy()
            df_semua_gabung = df_semua.merge(df_semua_ahp, on='Nama', how='left')
            
            # Format tampilan
            df_semua_gabung['Skor_AHP'] = df_semua_gabung['Skor_AHP'].round(2)
            df_semua_gabung['Probabilitas'] = df_semua_gabung['Probabilitas'].apply(lambda x: f"{x:.2%}")
            
            # Warna berdasarkan prediksi
            def warnai_prediksi(val):
                if val == 'Terpilih':
                    return 'background-color: #d4edda; color: #155724'
                else:
                    return 'background-color: #f8d7da; color: #721c24'
            
            st.dataframe(
                df_semua_gabung.style.applymap(warnai_prediksi, subset=['Prediksi']),
                use_container_width=True
            )
        else:
            # Fallback
            df_tampil = df[['Nama', 'Label', 'Prediksi', 'Probabilitas']].copy()
            df_tampil['Probabilitas'] = df_tampil['Probabilitas'].apply(lambda x: f"{x:.2%}")
            st.dataframe(
                df_tampil.style.applymap(warnai_prediksi, subset=['Prediksi']),
                use_container_width=True
            )
    # Di dalam show_dashboard function, setelah ringkasan cards

    # Top 3 Guru Cards
    if len(df_layak) > 0:
        st.markdown("### 🥇 Top 3 Guru Terbaik")
        
        col1, col2, col3 = st.columns(3)
        
        # Peringkat 1
        with col1:
            guru1 = df_layak.iloc[0]
            st.markdown(f"""
                <div style="background: linear-gradient(135deg, #ffd700 0%, #ffed4e 100%); 
                            padding: 1.5rem; border-radius: 15px; text-align: center;
                            box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                    <h1 style="font-size: 3rem; margin-bottom: 0;">🏆</h1>
                    <h3 style="color: #1f4e79; margin-bottom: 0.5rem;">#{guru1['Ranking']}</h3>
                    <h2 style="color: #1f4e79; margin-bottom: 0.5rem;">{guru1['Nama']}</h2>
                    <p style="font-size: 1.5rem; font-weight: bold; color: #1f4e79;">{guru1['Skor_AHP']:.2f}</p>
                    <span class="kategori-{guru1['Kategori'].lower().replace(' ', '-')}">
                        {guru1['Kategori']}
                    </span>
                </div>
            """, unsafe_allow_html=True)
        
        # Peringkat 2
        with col2:
            if len(df_layak) > 1:
                guru2 = df_layak.iloc[1]
                st.markdown(f"""
                    <div style="background: linear-gradient(135deg, #c0c0c0 0%, #e0e0e0 100%); 
                                padding: 1.5rem; border-radius: 15px; text-align: center;
                                box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                        <h1 style="font-size: 3rem; margin-bottom: 0;">🥈</h1>
                        <h3 style="color: #1f4e79; margin-bottom: 0.5rem;">#{guru2['Ranking']}</h3>
                        <h2 style="color: #1f4e79; margin-bottom: 0.5rem;">{guru2['Nama']}</h2>
                        <p style="font-size: 1.5rem; font-weight: bold; color: #1f4e79;">{guru2['Skor_AHP']:.2f}</p>
                        <span class="kategori-{guru2['Kategori'].lower().replace(' ', '-')}">
                            {guru2['Kategori']}
                        </span>
                    </div>
                """, unsafe_allow_html=True)
        
        # Peringkat 3
        with col3:
            if len(df_layak) > 2:
                guru3 = df_layak.iloc[2]
                st.markdown(f"""
                    <div style="background: linear-gradient(135deg, #cd7f32 0%, #daa520 100%); 
                                padding: 1.5rem; border-radius: 15px; text-align: center;
                                box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                        <h1 style="font-size: 3rem; margin-bottom: 0;">🥉</h1>
                        <h3 style="color: #1f4e79; margin-bottom: 0.5rem;">#{guru3['Ranking']}</h3>
                        <h2 style="color: #1f4e79; margin-bottom: 0.5rem;">{guru3['Nama']}</h2>
                        <p style="font-size: 1.5rem; font-weight: bold; color: #1f4e79;">{guru3['Skor_AHP']:.2f}</p>
                        <span class="kategori-{guru3['Kategori'].lower().replace(' ', '-')}">
                            {guru3['Kategori']}
                        </span>
                    </div>
                """, unsafe_allow_html=True)
    
    # Grafik Peringkat
    if len(df_layak) > 0:
        st.markdown("### 📊 Grafik Peringkat Guru")
        
        top_n = st.slider("Jumlah Guru yang Ditampilkan", 5, len(df_layak), 7)
        df_top = df_layak.head(top_n)
        
        colors = ['#ffd700' if i == 0 else '#c0c0c0' if i == 1 else '#cd7f32' if i == 2 else '#1f4e79' 
                 for i in range(len(df_top))]
        
        fig = px.bar(df_top, 
                     x='Skor_AHP', 
                     y='Nama', 
                     orientation='h',
                     title=f"Top {top_n} Guru Terbaik",
                     text='Skor_AHP',
                     color_discrete_sequence=colors)
        
        fig.update_traces(texttemplate='%{text:.2f}', textposition='outside')
        fig.update_layout(
            yaxis={'categoryorder': 'total ascending'},
            height=400,
            showlegend=False
        )
        
        st.plotly_chart(fig, use_container_width=True)