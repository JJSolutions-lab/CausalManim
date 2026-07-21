#!/usr/bin/env python3
"""Analyze tabular data for a regression-based causal walkthrough."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Analyze CSV or XLSX data and produce a causal teaching summary."
    )
    parser.add_argument("--input", required=True, help="Path to a CSV or XLSX file")
    parser.add_argument("--target", required=True, help="Outcome column")
    parser.add_argument("--treatment", required=True, help="Treatment column")
    parser.add_argument(
        "--controls",
        nargs="*",
        default=[],
        help="Optional control columns used for adjustment",
    )
    parser.add_argument("--sheet", help="Excel sheet name when reading XLSX")
    parser.add_argument(
        "--output",
        required=True,
        help="Path to the JSON summary that will be written",
    )
    return parser.parse_args()


def load_dataframe(path: Path, sheet: str | None) -> pd.DataFrame:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(path)
    if suffix in {".xlsx", ".xls"}:
        return pd.read_excel(path, sheet_name=sheet)
    raise ValueError(f"Unsupported file type: {path.suffix}")


def clean_value(value: Any) -> Any:
    if pd.isna(value):
        return None
    if isinstance(value, (np.integer, np.floating)):
        return float(value)
    return value


def summarize_preview(df: pd.DataFrame, limit: int = 5) -> list[dict[str, Any]]:
    preview = []
    for _, row in df.head(limit).iterrows():
        preview.append({column: clean_value(value) for column, value in row.items()})
    return preview


def summarize_encoded_preview(
    df: pd.DataFrame,
    treatment: str,
    controls: list[str],
    limit: int = 5,
) -> list[dict[str, Any]]:
    encoded = pd.get_dummies(df[[treatment, *controls]].head(limit), drop_first=True)
    preview = []
    for _, row in encoded.iterrows():
        preview.append({column: clean_value(value) for column, value in row.items()})
    return preview


def build_design_matrix(
    df: pd.DataFrame,
    treatment: str,
    controls: list[str],
) -> tuple[np.ndarray, list[str]]:
    predictors = [treatment, *controls]
    feature_frame = df[predictors].copy()
    feature_frame = pd.get_dummies(feature_frame, drop_first=True)
    feature_names = feature_frame.columns.tolist()
    matrix = feature_frame.astype(float).to_numpy()
    intercept = np.ones((matrix.shape[0], 1))
    return np.hstack([intercept, matrix]), ["intercept", *feature_names]


def fit_ols(design_matrix: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, float]:
    beta, _, _, _ = np.linalg.lstsq(design_matrix, y, rcond=None)
    predictions = design_matrix @ beta
    residual = y - predictions
    ss_res = float(np.sum(residual ** 2))
    ss_tot = float(np.sum((y - np.mean(y)) ** 2))
    r_squared = 1.0 - (ss_res / ss_tot) if ss_tot else 1.0
    return beta, r_squared


def main() -> None:
    args = parse_args()
    input_path = Path(args.input).expanduser().resolve()
    output_path = Path(args.output).expanduser().resolve()

    df = load_dataframe(input_path, args.sheet)

    required_columns = [args.target, args.treatment, *args.controls]
    missing = [column for column in required_columns if column not in df.columns]
    if missing:
        raise SystemExit(f"Missing required columns: {', '.join(missing)}")

    model_df = df[required_columns].dropna().copy()
    if len(model_df) < 3:
        raise SystemExit("Not enough complete rows after dropping missing values.")

    y = pd.to_numeric(model_df[args.target], errors="coerce")
    valid_index = y.dropna().index
    model_df = model_df.loc[valid_index].copy()
    y = y.loc[valid_index].astype(float).to_numpy()
    if len(model_df) < 3:
        raise SystemExit("Not enough numeric target values to fit the model.")

    design_matrix, feature_names = build_design_matrix(
        model_df, args.treatment, args.controls
    )
    coefficients, r_squared = fit_ols(design_matrix, y)

    coefficient_table = [
        {"feature": feature, "coefficient": round(float(value), 6)}
        for feature, value in zip(feature_names, coefficients)
    ]

    treatment_effect = next(
        (
            entry["coefficient"]
            for entry in coefficient_table
            if entry["feature"] == args.treatment
        ),
        None,
    )

    numeric_frame = model_df[[args.treatment, args.target]].apply(
        pd.to_numeric, errors="coerce"
    )
    correlation = (
        float(numeric_frame[args.treatment].corr(numeric_frame[args.target]))
        if numeric_frame.notna().all().all()
        else None
    )

    narrative = [
        f"Started with {len(df)} raw rows and {len(df.columns)} columns.",
        f"Focused on treatment `{args.treatment}` and outcome `{args.target}`.",
        f"Adjusted for {len(args.controls)} control variables: {', '.join(args.controls) or 'none'}.",
        (
            f"The regression coefficient for `{args.treatment}` is {treatment_effect}, "
            "which is the estimated change in the outcome after adjustment."
            if treatment_effect is not None
            else f"The treatment `{args.treatment}` expanded into encoded features during modeling."
        ),
        "This is an observational estimate and should be paired with causal assumptions before making strong causal claims.",
    ]

    result = {
        "input_file": str(input_path),
        "sheet": args.sheet,
        "row_count": int(len(df)),
        "model_row_count": int(len(model_df)),
        "columns": df.columns.tolist(),
        "target": args.target,
        "treatment": args.treatment,
        "controls": args.controls,
        "preview": summarize_preview(df),
        "encoded_preview": summarize_encoded_preview(
            model_df, args.treatment, args.controls
        ),
        "model_features": feature_names,
        "plot_points": [
            {
                "x": round(float(x_value), 6),
                "y": round(float(y_value), 6),
            }
            for x_value, y_value in zip(
                pd.to_numeric(model_df[args.treatment], errors="coerce"),
                y,
            )
        ],
        "missing_values": {
            column: int(value) for column, value in df.isna().sum().to_dict().items()
        },
        "correlation": None if correlation is None else round(correlation, 6),
        "r_squared": round(r_squared, 6),
        "coefficients": coefficient_table,
        "narrative": narrative,
        "causal_warning": (
            "Regression can adjust for observed confounders, but causality still depends on assumptions, design, and domain knowledge."
        ),
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"Wrote analysis to {output_path}")


if __name__ == "__main__":
    main()
