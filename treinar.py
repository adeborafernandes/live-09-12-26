"""Treina um modelo simples de churn e salva em model/modelo.joblib.

Roda DENTRO do docker build: quem constrói a imagem não precisa ter Python instalado.
Foco da live é o empacotamento, não o modelo: 4 colunas, uma regressão logística.
"""
import os

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUMERICAS = ["tenure", "MonthlyCharges"]
CATEGORICAS = ["Contract", "InternetService"]

df = pd.read_csv("data/telco-churn.csv")
X = df[NUMERICAS + CATEGORICAS]
y = (df["Churn"] == "Yes").astype(int)

X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

modelo = Pipeline([
    ("prep", ColumnTransformer([
        ("num", StandardScaler(), NUMERICAS),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAS),
    ])),
    ("clf", LogisticRegression(max_iter=1000)),
])
modelo.fit(X_tr, y_tr)

auc = roc_auc_score(y_te, modelo.predict_proba(X_te)[:, 1])
os.makedirs("model", exist_ok=True)
joblib.dump(modelo, "model/modelo.joblib")
print(f"Modelo salvo em model/modelo.joblib | AUC no teste: {auc:.3f}")
