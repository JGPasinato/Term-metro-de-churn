from hashlib import sha256
from io import BytesIO
from pathlib import Path

import joblib
import pandas as pd
import pytest
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split

from app import BRL_PER_DATA_UNIT, FEATURES, MODEL_PATH, create_app

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "dataset.csv"
DATASET_SHA = "16320c9c1ec72448db59aa0a26a0b95401046bef5d02fd3aeb906448e3055e91"


@pytest.fixture(scope="module")
def holdout():
    dataset = DATA_PATH.read_bytes().replace(b"\r\n", b"\n")
    assert sha256(dataset).hexdigest() == DATASET_SHA
    data = pd.read_csv(BytesIO(dataset))
    X = data.loc[:, list(FEATURES)].copy()
    X["TotalCharges"] = pd.to_numeric(X["TotalCharges"], errors="coerce")
    y = data["Churn"].eq("Yes").astype(int)
    _, X_test, _, y_test = train_test_split(X, y, test_size=0.20, stratify=y, random_state=42)
    assert len(X_test) == 1409
    return X_test, y_test


def test_exported_model_meets_holdout_targets(holdout):
    X, y = holdout
    model = joblib.load(MODEL_PATH)
    predictions = model.predict(X)
    assert set(predictions) == {0, 1}
    assert accuracy_score(y, predictions) >= 0.75
    assert f1_score(y, predictions, average="macro") >= 0.70


def test_api_matches_the_export_for_both_classes(holdout):
    X, _ = holdout
    X = X.dropna()
    model = joblib.load(MODEL_PATH)
    predicted = model.predict(X)
    client = create_app().test_client()

    for label in (0, 1):
        record = X.loc[predicted == label].iloc[0].to_dict()
        for field in ("MonthlyCharges", "TotalCharges"):
            record[field] = round(record[field] * BRL_PER_DATA_UNIT, 2)
        response = client.post("/predict", json=record)
        assert response.status_code == 200
        assert response.json["churn"] is bool(label)
