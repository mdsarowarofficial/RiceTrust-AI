"""Central config: paths, seed, split ratios. Imported by every notebook and the app."""
from pathlib import Path

SEED = 42

ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
DATA_EXTERNAL = ROOT / "data" / "external"
MODELS_DIR = ROOT / "models"
FIG_DIR = ROOT / "reports" / "figures"
RESULTS_DIR = ROOT / "reports" / "results"

KAGGLE_D1 = "mssmartypants/rice-type-classification"
KAGGLE_D2 = "muratkokludataset/rice-image-dataset"

# Filled/confirmed after Notebook 01 (verify against the real CSV!)
RAW_CSV_NAME = "riceClassification.csv"
TARGET_COL = "Class"
ID_COL = "id"
# Expected 10 features; names must be verified (e.g. "AspectRation" spelling).
FEATURE_COLS = [
    "Area", "MajorAxisLength", "MinorAxisLength", "Eccentricity",
    "ConvexArea", "EquivDiameter", "Extent", "Perimeter",
    "Roundness", "AspectRation",
]

# Stratified 60 / 20 / 20, then validation split into Val-A / Val-B
TEST_SIZE = 0.20
VAL_SIZE = 0.20          # of the whole dataset
VAL_A_FRACTION = 0.50    # Val-A: calibration fit, Val-B: conformal + OOD threshold

CV_FOLDS = 5


def ensure_dirs():
    for d in (DATA_RAW, DATA_PROCESSED, DATA_EXTERNAL, MODELS_DIR, FIG_DIR, RESULTS_DIR):
        d.mkdir(parents=True, exist_ok=True)

# Class 1 has 9,985 rows and class 0 has 8,200 rows in the data; the Kaggle dataset page lists
# Jasmine = 9,985 and Gonen = 8,200, so 1 = Jasmine, 0 = Gonen. (Inferred from counts - double check.)
CLASS_NAMES = {0: "Gonen", 1: "Jasmine"}
CONFORMAL_ALPHA = 0.01
