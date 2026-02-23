# utils/naive_bayes.py

import numpy as np
import pandas as pd
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.model_selection import LeaveOneOut

def train_naive_bayes(X, y):
    """
    Melatih model Naive Bayes dengan LOOCV
    """
    loo = LeaveOneOut()
    model = GaussianNB()
    
    y_pred_cv = np.zeros(len(y))
    y_prob_cv = np.zeros(len(y))
    
    for train_index, test_index in loo.split(X):
        X_train, X_test = X[train_index], X[test_index]
        y_train = y[train_index]
        
        model.fit(X_train, y_train)
        y_pred_cv[test_index] = model.predict(X_test)
        y_prob_cv[test_index] = model.predict_proba(X_test)[:, 1]
    
    # Train final model on all data
    model_final = GaussianNB()
    model_final.fit(X, y)
    
    return model_final, y_pred_cv, y_prob_cv

def evaluate_model(y_true, y_pred, y_prob):
    """
    Evaluasi performa model
    """
    # Metrik dasar
    acc = accuracy_score(y_true, y_pred)
    prec = precision_score(y_true, y_pred, zero_division=0)
    rec = recall_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)
    cm = confusion_matrix(y_true, y_pred)
    
    # Untuk kasus biner, pastikan confusion matrix 2x2
    if cm.shape == (1, 1):
        if y_true[0] == 1:
            cm = np.array([[0, 0], [0, cm[0,0]]])
        else:
            cm = np.array([[cm[0,0], 0], [0, 0]])
    elif cm.shape == (1, 2):
        if y_true[0] == 1:
            cm = np.array([[0, cm[0,0]], [0, cm[0,1]]])
        else:
            cm = np.array([[cm[0,0], cm[0,1]], [0, 0]])
    
    return {
        'accuracy': acc,
        'precision': prec,
        'recall': rec,
        'f1_score': f1,
        'confusion_matrix': cm
    }

def get_classification_results(df, feature_cols, model):
    """
    Mendapatkan hasil klasifikasi untuk semua data
    """
    X = df[feature_cols].values
    y_pred = model.predict(X)
    y_prob = model.predict_proba(X)[:, 1]
    
    df_results = df[['Nama', 'Label']].copy()
    df_results['Prediksi'] = np.where(y_pred == 1, 'Terpilih', 'Tidak Terpilih')
    df_results['Probabilitas'] = np.round(y_prob, 4)
    
    return df_results