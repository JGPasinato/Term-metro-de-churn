from math import isfinite

from flask import Flask, jsonify, render_template, request

CONTRACTS = {
    "Month-to-month": "Mensal",
    "One year": "Anual",
    "Two year": "Bienal",
}


def create_app():
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024

    @app.get("/")
    def index():
        return render_template("index.html", contracts=CONTRACTS)

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.post("/predict")
    def predict():
        if not request.is_json:
            return jsonify(error="Envie o corpo como JSON."), 415

        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify(error="Envie um objeto JSON válido."), 400

        # Contrato demonstrativo, a alinhar com o pipeline após o treino.
        tenure = payload.get("tenure")
        charges = payload.get("MonthlyCharges")
        contract = payload.get("Contract")
        if (
            set(payload) != {"tenure", "MonthlyCharges", "Contract"}
            or type(tenure) is not int
            or tenure < 0
            or type(charges) not in (int, float)
            or charges < 0
            or (isinstance(charges, float) and not isfinite(charges))
            or not isinstance(contract, str)
            or contract not in CONTRACTS
        ):
            return jsonify(error="Confira os três campos do formulário."), 400

        return jsonify(error="Modelo ainda não treinado; classificação indisponível."), 503

    @app.errorhandler(413)
    def payload_too_large(_error):
        return jsonify(error="Corpo da requisição excede o limite."), 413

    return app
