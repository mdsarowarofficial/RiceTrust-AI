import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
import pytest
from src import config as C
from src.pipeline import TrustPipeline, InputError


@pytest.fixture(scope="module")
def tp():
    return TrustPipeline()


@pytest.fixture(scope="module")
def train():
    return pd.read_csv(C.DATA_PROCESSED / "train.csv")


def test_columns_validated(tp):
    with pytest.raises(InputError):
        tp.predict(pd.DataFrame({"Area": [1000]}))


def test_nonpositive_area_rejected(tp, train):
    row = train[C.FEATURE_COLS].iloc[[0]].copy(); row["Area"] = -5
    with pytest.raises(InputError):
        tp.predict(row)


def test_output_shape_and_values(tp, train):
    out = tp.predict(train[C.FEATURE_COLS].head(50))
    assert len(out) == 50
    assert set(out.decision) <= {"Jasmine", "Gonen", "Needs Inspection", "Unknown"}
    assert out.p_jasmine.between(0, 1).all()


def test_typical_samples_are_answered(tp, train):
    out = tp.predict(train[C.FEATURE_COLS].sample(300, random_state=C.SEED))
    assert (out.decision.isin(["Jasmine", "Gonen"])).mean() > 0.9


def test_absurd_sample_is_unknown(tp, train):
    x = train[C.FEATURE_COLS].iloc[[0]] * 5
    assert tp.predict(x).decision.iloc[0] == "Unknown"
