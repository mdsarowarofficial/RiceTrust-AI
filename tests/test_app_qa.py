"""QA regression tests for the Streamlit app and input validation (run: python -m pytest tests -q)."""
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "app"))
from streamlit.testing.v1 import AppTest

from src import config as C
from src.pipeline import InputError, TrustPipeline

V = ROOT / "app" / "views"
PAGES = ["home.py", "1_Predict.py", "2_Batch_CSV.py", "3_Results.py", "4_Robustness_Lab.py", "5_Photo_Analyzer.py"]


@pytest.mark.parametrize("page", PAGES)
def test_page_loads_without_exception(page):
    at = AppTest.from_file(str(V / page), default_timeout=180).run()
    assert not at.exception


@pytest.mark.parametrize("label,expected", [
    ("Normal Jasmine", "Jasmine"), ("Normal Gonen", "Gonen"),
    ("Borderline (least confident in Val-B)", "Needs Inspection"),
    ("Out-of-range grain (synthetic, x2)", "Unknown")])
def test_demo_grain_decisions(label, expected):
    at = AppTest.from_file(str(V / "1_Predict.py"), default_timeout=180).run()
    names = [b.label for b in at.sidebar.button]
    at.sidebar.button[names.index(label)].click().run()
    html = " ".join(m.value for m in at.markdown)
    assert f"</span>{expected}</div>" in html


@pytest.mark.parametrize("area", [0.0, -5.0])
def test_non_positive_area_shows_error(area):
    at = AppTest.from_file(str(V / "1_Predict.py"), default_timeout=180).run()
    at.number_input(key="in_Area").set_value(area).run()
    assert not at.exception and len(at.error) == 1


@pytest.fixture(scope="module")
def pipe_and_rows():
    vb = pd.read_csv(C.DATA_PROCESSED / "val_b.csv")
    return TrustPipeline(), vb


def test_bad_inputs_raise_input_error(pipe_and_rows):
    tp, vb = pipe_and_rows
    X = vb[C.FEATURE_COLS].head(5)
    for bad in (X.drop(columns=["Area"]), X.assign(Area="abc"), X.assign(Area=float("nan")), X.iloc[0:0]):
        with pytest.raises(InputError):
            tp.predict(bad)


def test_good_inputs_work(pipe_and_rows):
    tp, vb = pipe_and_rows
    assert len(tp.predict(vb.head(5))) == 5                           # extra columns ignored
    assert len(tp.predict(vb[C.FEATURE_COLS].head(1))) == 1           # single row
    assert len(tp.predict(vb[C.FEATURE_COLS].head(5).astype(str))) == 5  # numbers as text


def _tiles(step):
    import glob
    import cv2
    import numpy as np
    fs = sorted(glob.glob(str(C.DATA_EXTERNAL / "images" / "Jasmine" / "*.jpg")))[:6]
    ims = [cv2.imread(f) for f in fs]
    canvas = np.zeros((520, 520, 3), np.uint8)
    pos = [(0, 5), (step, 15), (2 * step, 5), (0, step + 5), (step, step + 15), (2 * step, step + 5)]
    for im, (x, y) in zip(ims, pos):
        h, w = im.shape[:2]
        roi = canvas[y:y + h, x:x + w]
        canvas[y:y + h, x:x + w] = np.maximum(roi, im[:roi.shape[0], :roi.shape[1]])
    return cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY)


def test_photo_merge_guard():
    from src.image_features import features_all_grains
    _, _, m_clean = features_all_grains(_tiles(150))     # grains separate
    _, _, m_touch = features_all_grains(_tiles(120))     # two grains overlap
    assert m_clean.sum() == 0
    assert m_touch.sum() >= 1
