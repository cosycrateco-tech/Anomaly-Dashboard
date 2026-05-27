"""
Anomaly Detection Dashboard — Test Suite
==========================================
Author : Ayabonga | Trishield Analytics & Security
Run    : python -m pytest tests/ -v
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

from config import FEATURE_COLUMNS, CONTAMINATION, RANDOM_STATE, SERIES_LENGTH
from generate_data import generate


@pytest.fixture(scope="module")
def dataset():
    return generate(n=200)


@pytest.fixture(scope="module")
def trained(dataset):
    X = dataset[FEATURE_COLUMNS]
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    model = IsolationForest(
        n_estimators=50,
        contamination=CONTAMINATION,
        random_state=RANDOM_STATE,
    )
    model.fit(X_scaled)
    return model, scaler, X_scaled


def test_dataset_shape(dataset):
    assert len(dataset) == 200
    for col in FEATURE_COLUMNS:
        assert col in dataset.columns
    assert "is_anomaly" in dataset.columns
    assert "timestamp" in dataset.columns


def test_anomaly_injection_rate(dataset):
    rate = dataset["is_anomaly"].mean()
    assert 0.01 <= rate <= 0.15


def test_no_nulls(dataset):
    assert dataset[FEATURE_COLUMNS].isnull().sum().sum() == 0


def test_model_predicts(trained):
    model, scaler, X_scaled = trained
    preds = model.predict(X_scaled)
    assert set(preds).issubset({1, -1})
    assert len(preds) == len(X_scaled)


def test_scores_range(trained):
    model, scaler, X_scaled = trained
    scores = model.decision_function(X_scaled)
    assert scores.min() < 0 < scores.max()


def test_contamination_respected(trained, dataset):
    model, scaler, X_scaled = trained
    preds = model.predict(X_scaled)
    detected_rate = (preds == -1).mean()
    assert 0.01 <= detected_rate <= 0.20
