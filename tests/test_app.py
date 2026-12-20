from pathlib import Path

import pytest

from app import BRL_PER_DATA_UNIT, create_app


@pytest.fixture(scope="module")
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


EXAMPLE = {
    "tenure": 12, "MonthlyCharges": 65.0 * BRL_PER_DATA_UNIT,
    "TotalCharges": 780.0 * BRL_PER_DATA_UNIT, "Contract": "Month-to-month",
    "PhoneService": "Yes", "MultipleLines": "No", "InternetService": "DSL",
    "OnlineSecurity": "No", "OnlineBackup": "No", "DeviceProtection": "No",
    "TechSupport": "No", "StreamingTV": "No", "StreamingMovies": "No",
    "PaperlessBilling": "No", "PaymentMethod": "Electronic check",
}


def test_index(client):
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Termômetro de churn" in html
    assert "Valor mensal (R$)" in html
    assert client.get("/static/app.js").status_code == 200
    assert client.get("/static/style.css").status_code == 200


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json == {"status": "ok", "model_ready": True}


def test_valid_profile_is_classified(client):
    response = client.post("/predict", json=EXAMPLE)
    assert response.status_code == 200
    assert type(response.json["churn"]) is bool
    expected = "Risco sinalizado" if response.json["churn"] else "Risco não sinalizado"
    assert response.json["classification"] == expected


def test_optional_charge_uses_model_imputation(client):
    response = client.post("/predict", json={**EXAMPLE, "TotalCharges": None})
    assert response.status_code == 200


def test_valid_profile_reports_missing_model(tmp_path: Path):
    client = create_app(tmp_path / "model.joblib").test_client()
    assert client.get("/health").json["model_ready"] is False
    response = client.post("/predict", json=EXAMPLE)
    assert response.status_code == 503
    assert "Modelo indisponível" in response.json["error"]


@pytest.mark.parametrize(
    "payload",
    [
        {},
        [],
        {**EXAMPLE, "tenure": True},
        {**EXAMPLE, "tenure": -1},
        {**EXAMPLE, "MonthlyCharges": "65"},
        {**EXAMPLE, "MonthlyCharges": float("inf")},
        {**EXAMPLE, "MonthlyCharges": float("nan")},
        {**EXAMPLE, "TotalCharges": -1},
        {**EXAMPLE, "Contract": []},
        {**EXAMPLE, "Contract": "Unknown"},
        {**EXAMPLE, "customerID": "do-not-send"},
    ],
)
def test_invalid_profile(client, payload):
    response = client.post("/predict", json=payload)
    assert response.status_code == 400
    assert "error" in response.json


def test_malformed_json(client):
    response = client.post("/predict", data="{", content_type="application/json")
    assert response.status_code == 400


def test_form_encoded_body_is_not_json(client):
    response = client.post("/predict", data=EXAMPLE)
    assert response.status_code == 415


def test_oversized_request(client):
    response = client.post("/predict", json={"oversized": "a" * 17000})
    assert response.status_code == 413
    assert "error" in response.json
