import pytest

from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


EXAMPLE = {"tenure": 12, "MonthlyCharges": 65.0, "Contract": "Month-to-month"}


def test_index(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Termômetro de churn" in response.get_data(as_text=True)
    assert client.get("/static/app.js").status_code == 200
    assert client.get("/static/style.css").status_code == 200


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json == {"status": "ok"}


def test_valid_profile_reports_missing_model(client):
    response = client.post("/predict", json=EXAMPLE)
    assert response.status_code == 503
    assert "Modelo ainda não treinado" in response.json["error"]


@pytest.mark.parametrize(
    "payload",
    [
        {},
        [],
        {**EXAMPLE, "tenure": True},
        {**EXAMPLE, "tenure": -1},
        {**EXAMPLE, "MonthlyCharges": "65"},
        {**EXAMPLE, "MonthlyCharges": float("inf")},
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
