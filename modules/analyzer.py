import pandas as pd
import numpy as np


def get_summary(df: pd.DataFrame) -> dict:
    total_cells = df.shape[0] * df.shape[1]
    missing_total = df.isnull().sum().sum()
    return {
        "rows": df.shape[0],
        "columns": df.shape[1],
        "total_cells": total_cells,
        "missing_total": int(missing_total),
        "missing_pct": round(missing_total / total_cells * 100, 2) if total_cells else 0,
        "duplicate_rows": int(df.duplicated().sum()),
        "numeric_cols": list(df.select_dtypes(include=np.number).columns),
        "categorical_cols": list(df.select_dtypes(include=["object", "category"]).columns),
        "datetime_cols": list(df.select_dtypes(include=["datetime"]).columns),
    }


def get_column_profile(df: pd.DataFrame) -> pd.DataFrame:
    records = []
    for col in df.columns:
        series = df[col]
        missing = int(series.isnull().sum())
        missing_pct = round(missing / len(series) * 100, 1) if len(series) else 0
        dtype = str(series.dtype)
        unique = int(series.nunique())

        record = {
            "Sütun": col,
            "Tip": dtype,
            "Benzersiz": unique,
            "Eksik": missing,
            "Eksik %": missing_pct,
        }

        if pd.api.types.is_numeric_dtype(series):
            record["Min"] = round(series.min(), 3) if not series.isnull().all() else None
            record["Max"] = round(series.max(), 3) if not series.isnull().all() else None
            record["Ortalama"] = round(series.mean(), 3) if not series.isnull().all() else None
            record["Std"] = round(series.std(), 3) if not series.isnull().all() else None
        else:
            record["Min"] = None
            record["Max"] = None
            record["Ortalama"] = None
            record["Std"] = None

        records.append(record)

    return pd.DataFrame(records)


def detect_outliers_iqr(df: pd.DataFrame) -> dict:
    result = {}
    numeric_cols = df.select_dtypes(include=np.number).columns
    for col in numeric_cols:
        series = df[col].dropna()
        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        outlier_mask = (df[col] < lower) | (df[col] > upper)
        count = int(outlier_mask.sum())
        if count > 0:
            result[col] = {
                "count": count,
                "pct": round(count / len(df) * 100, 2),
                "lower_bound": round(lower, 3),
                "upper_bound": round(upper, 3),
            }
    return result


def get_missing_heatmap_data(df: pd.DataFrame) -> pd.DataFrame:
    missing = df.isnull().astype(int)
    return missing


def infer_column_roles(df: pd.DataFrame) -> dict:
    roles = {}
    for col in df.columns:
        series = df[col].dropna()
        unique_ratio = series.nunique() / len(series) if len(series) else 0

        if pd.api.types.is_numeric_dtype(series):
            if series.nunique() <= 2:
                roles[col] = "binary"
            elif series.nunique() <= 15:
                roles[col] = "categorical_numeric"
            else:
                roles[col] = "continuous"
        elif pd.api.types.is_object_dtype(series):
            if unique_ratio > 0.9:
                roles[col] = "id_like"
            elif series.nunique() <= 20:
                roles[col] = "categorical"
            else:
                roles[col] = "high_cardinality_text"
        else:
            roles[col] = "other"
    return roles
