"""Load, validate, clean and split D1 (Rice Type Classification)."""
import pandas as pd
from sklearn.model_selection import train_test_split

from . import config as C


def load_raw(path=None) -> pd.DataFrame:
    path = path or (C.DATA_RAW / C.RAW_CSV_NAME)
    return pd.read_csv(path)


def validate(df: pd.DataFrame) -> dict:
    """Return a report dict of basic sanity checks (does not modify df)."""
    feats = [c for c in df.columns if c not in (C.TARGET_COL, C.ID_COL)]
    report = {
        "shape": df.shape,
        "columns": list(df.columns),
        "missing_total": int(df.isna().sum().sum()),
        "duplicates_excl_id": int(df.drop(columns=[C.ID_COL], errors="ignore").duplicated().sum()),
        "class_counts": df[C.TARGET_COL].value_counts().to_dict() if C.TARGET_COL in df else None,
        "has_id": C.ID_COL in df.columns,
        "nonpositive_area": int((df["Area"] <= 0).sum()) if "Area" in df else None,
        "eccentricity_out_of_range": int(((df["Eccentricity"] < 0) | (df["Eccentricity"] > 1)).sum())
        if "Eccentricity" in df else None,
        "n_features": len(feats),
    }
    return report


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Drop id column and exact duplicate rows (checked BEFORE splitting)."""
    df = df.drop(columns=[C.ID_COL], errors="ignore")
    return df.drop_duplicates().reset_index(drop=True)


def split(df: pd.DataFrame):
    """Stratified 60/20/20 split; validation further split into Val-A / Val-B.

    Returns dict of DataFrames: train, val_a, val_b, test.
    """
    train, rest = train_test_split(
        df, test_size=C.TEST_SIZE + C.VAL_SIZE, stratify=df[C.TARGET_COL], random_state=C.SEED
    )
    val, test = train_test_split(
        rest, test_size=C.TEST_SIZE / (C.TEST_SIZE + C.VAL_SIZE),
        stratify=rest[C.TARGET_COL], random_state=C.SEED,
    )
    val_a, val_b = train_test_split(
        val, test_size=1 - C.VAL_A_FRACTION, stratify=val[C.TARGET_COL], random_state=C.SEED
    )
    return {"train": train, "val_a": val_a, "val_b": val_b, "test": test}
