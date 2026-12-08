"""API de previsão de churn. Abra http://localhost:8000/docs para testar pelo navegador."""
from typing import Literal

import joblib
import pandas as pd
import sklearn
from fastapi import FastAPI
from pydantic import BaseModel, Field

VERSAO_API = "1.0"

app = FastAPI(title="Churn API", version=VERSAO_API)
modelo = joblib.load("model/modelo.joblib")


class Cliente(BaseModel):
    tenure: int = Field(..., ge=0, description="Meses como cliente", examples=[2])
    MonthlyCharges: float = Field(..., ge=0, description="Fatura mensal", examples=[85.5])
    Contract: Literal["Month-to-month", "One year", "Two year"] = "Month-to-month"
    InternetService: Literal["DSL", "Fiber optic", "No"] = "Fiber optic"


@app.get("/health")
def health():
    # Mostra as versões que estão DENTRO do container: é o "gerenciamento de pacotes" na prática.
    return {"status": "ok", "versao_api": VERSAO_API, "scikit_learn": sklearn.__version__}


@app.post("/predict")
def predict(cliente: Cliente):
    prob = float(modelo.predict_proba(pd.DataFrame([cliente.model_dump()]))[0, 1])
    return {"probabilidade_churn": round(prob, 3), "vai_cancelar": prob >= 0.5}
