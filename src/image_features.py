"""OpenCV feature extraction: one grain image -> the same 10 measurements as D1 (pixel units).

Definitions follow skimage.regionprops: axes from the second central moments (ellipse with the
same moments), ConvexArea = convex hull pixel area, Roundness = 4*pi*Area/Perimeter^2,
AspectRation = Major/Minor (D1 spelling kept), Extent = Area / bounding-box area.
"""
import cv2
import numpy as np
import pandas as pd

from . import config as C


def _grain_mask(gray):
    _, m = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    if m[0, 0] == 255 and m.mean() > 127:  # make sure grain is the foreground
        m = 255 - m
    return m


def features_from_mask(mask):
    """10 features for the largest connected component of a binary mask (None if empty)."""
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not cnts:
        return None
    cnt = max(cnts, key=cv2.contourArea)
    single = np.zeros_like(mask)
    cv2.drawContours(single, [cnt], -1, 255, -1)
    area = float(np.count_nonzero(single))
    if area < 10:
        return None
    mu = cv2.moments(single, binaryImage=True)
    a, b, c = mu["mu20"] / mu["m00"], mu["mu11"] / mu["m00"], mu["mu02"] / mu["m00"]
    common = np.sqrt(((a - c) / 2) ** 2 + b ** 2)
    l1, l2 = (a + c) / 2 + common, (a + c) / 2 - common
    major, minor = 4 * np.sqrt(l1), 4 * np.sqrt(max(l2, 1e-9))
    ecc = np.sqrt(1 - (minor / major) ** 2)
    hull = cv2.convexHull(cnt)
    hull_mask = np.zeros_like(mask)
    cv2.drawContours(hull_mask, [hull], -1, 255, -1)
    conv = float(np.count_nonzero(hull_mask))
    perim = float(cv2.arcLength(cnt, True))
    _, _, w, h = cv2.boundingRect(cnt)
    return {
        "Area": area, "MajorAxisLength": major, "MinorAxisLength": minor,
        "Eccentricity": ecc, "ConvexArea": conv,
        "EquivDiameter": float(np.sqrt(4 * area / np.pi)),
        "Extent": area / (w * h), "Perimeter": perim,
        "Roundness": 4 * np.pi * area / perim ** 2, "AspectRation": major / minor,
    }


def features_from_image(path):
    gray = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if gray is None:
        return None
    return features_from_mask(_grain_mask(gray))


def extract_folder(root):
    """root/<Variety>/*.jpg -> DataFrame (Variety, File, 10 features). Unreadable images are skipped."""
    from pathlib import Path
    rows = []
    for vdir in sorted(p for p in Path(root).iterdir() if p.is_dir()):
        for img in sorted(vdir.glob("*.jpg")):
            f = features_from_image(img)
            if f is not None:
                rows.append({"Variety": vdir.name, "File": img.name, **f})
    return pd.DataFrame(rows)[["Variety", "File"] + C.FEATURE_COLS]


def features_all_grains(gray, min_area_frac=0.3):
    """Multi-grain photo -> (DataFrame of per-grain features, list of contours, bool array 'suspect_merged').
    Grains = external contours with area >= min_area_frac * median area; border-touching blobs are dropped.
    suspect_merged marks blobs that probably are 2+ touching grains (low solidity, or area > 1.6x the 25th-percentile
    area); they should not be classified as single grains."""
    mask = _grain_mask(gray)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    h, w = gray.shape
    cnts = [c for c in cnts if cv2.contourArea(c) >= 30]
    if not cnts:
        return pd.DataFrame(columns=C.FEATURE_COLS), [], np.zeros(0, bool)
    med = float(np.median([cv2.contourArea(c) for c in cnts]))
    keep, rows = [], []
    for c in cnts:
        x, y, bw, bh = cv2.boundingRect(c)
        if cv2.contourArea(c) < min_area_frac * med or x == 0 or y == 0 or x + bw >= w or y + bh >= h:
            continue
        single = np.zeros_like(mask)
        cv2.drawContours(single, [c], -1, 255, -1)
        f = features_from_mask(single)
        if f is not None:
            rows.append(f); keep.append(c)
    df = pd.DataFrame(rows, columns=C.FEATURE_COLS)
    if df.empty:
        return df, keep, np.zeros(0, bool)
    solidity = (df.Area / df.ConvexArea).values
    suspect = (solidity < 0.93) | (df.Area.values > 1.6 * np.percentile(df.Area.values, 25))
    return df, keep, suspect
