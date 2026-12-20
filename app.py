from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request

MODEL_PATH = Path(__file__).resolve().parent / "models" / "model.joblib"
# Escala fixa de demonstração, não uma cotação de câmbio.
BRL_PER_DATA_UNIT = 5.0
NUMERIC = ("tenure", "MonthlyCharges", "TotalCharges")
YES_NO = {"No": "Não", "Yes": "Sim"}
INTERNET_ADDON = {**YES_NO, "No internet service": "Sem internet"}
CATEGORIES = {
    "Contract": ("Tipo de contrato", {"Month-to-month": "Mensal", "One year": "Anual", "Two year": "Bienal"}),
    "PhoneService": ("Serviço de telefone", {"Yes": "Sim", "No": "Não"}),
    "MultipleLines": ("Múltiplas linhas", {**YES_NO, "No phone service": "Sem telefone"}),
    "InternetService": ("Serviço de internet", {"DSL": "DSL", "Fiber optic": "Fibra óptica", "No": "Sem internet"}),
    "OnlineSecurity": ("Segurança on-line", INTERNET_ADDON),
    "OnlineBackup": ("Backup on-line", INTERNET_ADDON),
    "DeviceProtection": ("Proteção de dispositivos", INTERNET_ADDON),
    "TechSupport": ("Suporte técnico", INTERNET_ADDON),
    "StreamingTV": ("Streaming de TV", INTERNET_ADDON),
    "StreamingMovies": ("Streaming de filmes", INTERNET_ADDON),
    "PaperlessBilling": ("Fatura digital", YES_NO),
    "PaymentMethod": ("Forma de pagamento", {
        "Electronic check": "Cheque eletrônico",
        "Mailed check": "Cheque por correio",
        "Bank transfer (automatic)": "Transferência automática",
        "Credit card (automatic)": "Cartão de crédito automático",
    }),
}
FEATURES = (*NUMERIC, *CATEGORIES)


def create_app(model_path=MODEL_PATH):
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024
    try:
        # Arquivo local, produzido pelo notebook; nunca aceitar um upload como modelo.
        model = joblib.load(model_path)
    except FileNotFoundError:
        model = None
    if model is not None and tuple(model.feature_names_in_) != FEATURES:
        raise RuntimeError("As colunas do modelo não correspondem à API.")

    @app.get("/")
    def index():
        return render_template("index.html", categories=CATEGORIES)

    @app.get("/health")
    def health():
        return jsonify(status="ok", model_ready=model is not None)

    @app.post("/predict")
    def predict():
        if not request.is_json:
            return jsonify(error="Envie o corpo como JSON."), 415

        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify(error="Envie um objeto JSON válido."), 400

        if set(payload) != set(FEATURES):
            return jsonify(error="Envie apenas os campos do formulário."), 400

        tenure = payload["tenure"]
        if type(tenure) is not int or not 0 <= tenure <= 1200:
            return jsonify(error="Informe o tempo de contrato em meses inteiros."), 400

        for field in ("MonthlyCharges", "TotalCharges"):
            amount = payload[field]
            if field == "TotalCharges" and amount is None:
                continue
            if type(amount) not in (int, float) or not 0 <= amount <= 1_000_000:
                return jsonify(error="Informe valores em reais entre 0 e 1.000.000."), 400
        for field, (label, choices) in CATEGORIES.items():
            value = payload[field]
            if not isinstance(value, str) or value not in choices:
                return jsonify(error=f"Selecione uma opção válida em {label}."), 400

        if model is None:
            return jsonify(error="Modelo indisponível. Confira o arquivo models/model.joblib."), 503

        features = dict(payload)
        for field in ("MonthlyCharges", "TotalCharges"):
            amount = features[field]
            features[field] = amount / BRL_PER_DATA_UNIT if amount is not None else float("nan")
        churn = bool(model.predict(pd.DataFrame([features], columns=FEATURES))[0])
        return jsonify(churn=churn, classification="Risco sinalizado" if churn else "Risco não sinalizado")

    @app.errorhandler(413)
    def payload_too_large(_error):
        return jsonify(error="Corpo da requisição excede o limite."), 413

    return app
