import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, MinMaxScaler, StandardScaler


# ── Missing Values ──────────────────────────────────────────────────────────

def drop_missing_rows(df: pd.DataFrame, threshold: float = 0.5) -> tuple[pd.DataFrame, dict]:
    before = len(df)
    max_missing = int(df.shape[1] * threshold)
    df = df.dropna(thresh=df.shape[1] - max_missing)
    dropped = before - len(df)
    return df, {"dropped_rows": dropped, "threshold": threshold}


def drop_missing_columns(df: pd.DataFrame, threshold: float = 0.5) -> tuple[pd.DataFrame, dict]:
    before_cols = list(df.columns)
    missing_pct = df.isnull().mean()
    drop_cols = missing_pct[missing_pct > threshold].index.tolist()
    df = df.drop(columns=drop_cols)
    return df, {"dropped_columns": drop_cols}


def fill_numeric_missing(df: pd.DataFrame, strategy: str = "mean") -> tuple[pd.DataFrame, dict]:
    numeric_cols = df.select_dtypes(include=np.number).columns
    filled = {}
    for col in numeric_cols:
        if df[col].isnull().any():
            if strategy == "mean":
                val = df[col].mean()
            elif strategy == "median":
                val = df[col].median()
            elif strategy == "zero":
                val = 0
            else:
                val = df[col].mean()
            df[col] = df[col].fillna(val)
            filled[col] = round(val, 4)
    return df, {"strategy": strategy, "filled_columns": filled}


def fill_categorical_missing(df: pd.DataFrame, strategy: str = "mode") -> tuple[pd.DataFrame, dict]:
    cat_cols = df.select_dtypes(include=["object", "category"]).columns
    filled = {}
    for col in cat_cols:
        if df[col].isnull().any():
            if strategy == "mode":
                val = df[col].mode()[0] if not df[col].mode().empty else "Unknown"
            elif strategy == "unknown":
                val = "Unknown"
            else:
                val = "Unknown"
            df[col] = df[col].fillna(val)
            filled[col] = val
    return df, {"strategy": strategy, "filled_columns": filled}


# ── Duplicates ───────────────────────────────────────────────────────────────

def remove_duplicates(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    before = len(df)
    df = df.drop_duplicates()
    removed = before - len(df)
    return df, {"removed_rows": removed}


# ── Outliers ─────────────────────────────────────────────────────────────────

def remove_outliers_iqr(df: pd.DataFrame, cols: list) -> tuple[pd.DataFrame, dict]:
    before = len(df)
    mask = pd.Series([True] * len(df), index=df.index)
    bounds = {}
    for col in cols:
        if col not in df.columns:
            continue
        q1 = df[col].quantile(0.25)
        q3 = df[col].quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        mask = mask & (df[col] >= lower) & (df[col] <= upper)
        bounds[col] = {"lower": round(lower, 3), "upper": round(upper, 3)}
    df = df[mask]
    return df, {"removed_rows": before - len(df), "bounds": bounds}


def cap_outliers_iqr(df: pd.DataFrame, cols: list) -> tuple[pd.DataFrame, dict]:
    capped = {}
    for col in cols:
        if col not in df.columns:
            continue
        q1 = df[col].quantile(0.25)
        q3 = df[col].quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        before_count = ((df[col] < lower) | (df[col] > upper)).sum()
        df[col] = df[col].clip(lower=lower, upper=upper)
        capped[col] = {"lower": round(lower, 3), "upper": round(upper, 3), "capped_count": int(before_count)}
    return df, {"capped_columns": capped}


# ── Encoding ──────────────────────────────────────────────────────────────────

def label_encode(df: pd.DataFrame, cols: list) -> tuple[pd.DataFrame, dict]:
    mappings = {}
    for col in cols:
        if col not in df.columns:
            continue
        le = LabelEncoder()
        df[col] = le.fit_transform(df[col].astype(str))
        mappings[col] = dict(enumerate(le.classes_))
    return df, {"encoded_columns": list(mappings.keys()), "mappings": mappings}


def onehot_encode(df: pd.DataFrame, cols: list) -> tuple[pd.DataFrame, dict]:
    original_cols = len(df.columns)
    df = pd.get_dummies(df, columns=[c for c in cols if c in df.columns], drop_first=False)
    new_cols = len(df.columns)
    return df, {"encoded_columns": cols, "new_columns_added": new_cols - original_cols}


# ── Scaling ───────────────────────────────────────────────────────────────────

def minmax_scale(df: pd.DataFrame, cols: list) -> tuple[pd.DataFrame, dict]:
    valid_cols = [c for c in cols if c in df.columns]
    scaler = MinMaxScaler()
    df[valid_cols] = scaler.fit_transform(df[valid_cols])
    return df, {"scaled_columns": valid_cols, "method": "min-max [0,1]"}


def standard_scale(df: pd.DataFrame, cols: list) -> tuple[pd.DataFrame, dict]:
    valid_cols = [c for c in cols if c in df.columns]
    scaler = StandardScaler()
    df[valid_cols] = scaler.fit_transform(df[valid_cols])
    return df, {"scaled_columns": valid_cols, "method": "standard (mean=0, std=1)"}


# ── Auto Preprocessing ────────────────────────────────────────────────────────

def auto_preprocess(df: pd.DataFrame) -> tuple[pd.DataFrame, list]:
    logs = []

    # 1. Yüksek eksik sütunları düşür (>%60)
    df, info = drop_missing_columns(df, threshold=0.6)
    if info["dropped_columns"]:
        logs.append(("Sütun Silme", info))

    # 2. Duplicate satırları sil
    df, info = remove_duplicates(df)
    if info["removed_rows"] > 0:
        logs.append(("Duplicate Silme", info))

    # 3. Eksik sayısal değerleri median ile doldur
    df, info = fill_numeric_missing(df, strategy="median")
    if info["filled_columns"]:
        logs.append(("Sayısal Eksik Doldurma", info))

    # 4. Eksik kategorik değerleri mode ile doldur
    df, info = fill_categorical_missing(df, strategy="mode")
    if info["filled_columns"]:
        logs.append(("Kategorik Eksik Doldurma", info))

    # 5. Outlier'ları kap (sil değil, kırp)
    numeric_cols = list(df.select_dtypes(include=np.number).columns)
    if numeric_cols:
        df, info = cap_outliers_iqr(df, numeric_cols)
        logs.append(("Outlier Kırpma (IQR)", info))

    return df, logs
