# pages/evaluasi.py

import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import roc_curve, auc
import numpy as np
import pandas as pd

def show_evaluasi(metrics, y_true, y_prob_cv):
    """
    Menampilkan halaman evaluasi model
    """
    st.markdown("""
        <div class="fade-in">
            <h2 style="color: #1f4e79; margin-bottom: 1.5rem;">
                📈 Evaluasi Model Naive Bayes
            </h2>
        </div>
    """, unsafe_allow_html=True)
    
    # Metrics Cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
            <div class="metric-card">
                <h3>Accuracy</h3>
                <div class="metric-value">{metrics['accuracy']:.3f}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
            <div class="metric-card" style="border-left-color: #28a745;">
                <h3>Precision</h3>
                <div class="metric-value" style="color: #28a745;">{metrics['precision']:.3f}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
            <div class="metric-card" style="border-left-color: #ffc107;">
                <h3>Recall</h3>
                <div class="metric-value" style="color: #ffc107;">{metrics['recall']:.3f}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
            <div class="metric-card" style="border-left-color: #dc3545;">
                <h3>F1-Score</h3>
                <div class="metric-value" style="color: #dc3545;">{metrics['f1_score']:.3f}</div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Confusion Matrix
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.markdown("### Confusion Matrix")
        
        cm = metrics['confusion_matrix']
        
        # Pastikan confusion matrix 2x2
        if cm.shape == (2, 2):
            fig, ax = plt.subplots(figsize=(6, 4))
            sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=ax,
                       xticklabels=['Tidak Terpilih', 'Terpilih'],
                       yticklabels=['Tidak Terpilih', 'Terpilih'])
            ax.set_ylabel('Aktual')
            ax.set_xlabel('Prediksi')
            plt.title('Confusion Matrix')
            st.pyplot(fig)
            
            # Interpretasi
            tn, fp, fn, tp = cm.ravel()
            
            st.info(f"""
            **Interpretasi:**
            - True Positive (TP): {tp} guru terpilih diprediksi benar
            - True Negative (TN): {tn} guru tidak terpilih diprediksi benar
            - False Positive (FP): {fp} guru tidak terpilih diprediksi terpilih
            - False Negative (FN): {fn} guru terpilih diprediksi tidak terpilih
            """)
        else:
            st.warning("Confusion matrix tidak valid")
    
    with col_right:
        st.markdown("### ROC Curve")
        
        if y_prob_cv is not None and len(np.unique(y_true)) > 1:
            fpr, tpr, _ = roc_curve(y_true, y_prob_cv)
            roc_auc = auc(fpr, tpr)
            
            fig, ax = plt.subplots(figsize=(6, 4))
            ax.plot(fpr, tpr, color='darkorange', lw=2, label=f'ROC (AUC = {roc_auc:.3f})')
            ax.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--', label='Random')
            ax.set_xlim([0.0, 1.0])
            ax.set_ylim([0.0, 1.05])
            ax.set_xlabel('False Positive Rate')
            ax.set_ylabel('True Positive Rate')
            ax.set_title('ROC Curve')
            ax.legend(loc="lower right")
            ax.grid(True, alpha=0.3)
            st.pyplot(fig)
            
            # Interpretasi AUC
            if roc_auc >= 0.9:
                st.success(f"✅ **Excellent Classifier** (AUC = {roc_auc:.3f})")
            elif roc_auc >= 0.8:
                st.success(f"✅ **Good Classifier** (AUC = {roc_auc:.3f})")
            elif roc_auc >= 0.7:
                st.warning(f"⚠️ **Fair Classifier** (AUC = {roc_auc:.3f})")
            else:
                st.error(f"❌ **Poor Classifier** (AUC = {roc_auc:.3f})")
        else:
            st.warning("Tidak dapat membuat ROC Curve (hanya satu kelas)")