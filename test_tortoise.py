import pandas as pd
import pytest
from tortoise import TortoiseExperiment
from model_full import build_full_features
from model_control import build_control_features

def test_feature_builders():
    df = pd.read_csv("example_data.csv")
    cols = ["sensor_a", "sensor_b", "sensor_c"]
    full = build_full_features(df, cols)
    ctrl = build_control_features(df, cols)
    assert len(full) == len(df)
    assert len(ctrl) == len(df)
    assert "coherence" in full.columns
    assert "coherence" not in ctrl.columns

def test_experiment_runs():
    df = pd.read_csv("example_data.csv")
    exp = TortoiseExperiment(
        target_column="failure",
        time_column="time",
        feature_columns=["sensor_a", "sensor_b", "sensor_c"],
    )
    result = exp.run(df)
    assert "full" in result
    assert "control" in result
    assert "delta_brier_control_minus_full" in result

def test_experiment_runs_with_unaliased_feature_columns():
    df = pd.read_csv("example_data.csv")
    exp = TortoiseExperiment(
        target_column="failure",
        time_column="time",
        feature_columns=["sensor_a", "sensor_b", "sensor_c"],
    )
    result = exp.run(df)
    assert result["n_train"] + result["n_test"] == len(df)
    assert 0.0 <= result["logistic"]["brier"] <= 1.0

def test_experiment_rejects_target_column_as_feature():
    df = pd.read_csv("example_data.csv")
    exp = TortoiseExperiment(
        target_column="failure",
        time_column="time",
        feature_columns=["sensor_a", "sensor_b", "failure"],
    )
    with pytest.raises(ValueError, match="target column"):
        exp.run(df)
