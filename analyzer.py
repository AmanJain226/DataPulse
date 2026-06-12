import pandas as pd
import numpy as np

def load_csv(file):
    df = pd.read_csv(file)
    df = df.dropna()
    df = df.reset_index(drop=True)
    return df

def compute_stats(df, x_col, y_col):
    try:
        correlation = df[[x_col, y_col]].corr().iloc[0, 1]

        if pd.isna(correlation) or np.isnan(correlation):
            correlation = 0.0
            trend = "no trend detected"
        else:
            correlation = round(correlation, 2)
            trend = "positive" if correlation > 0 else "negative"

        return {
            "mean_x": round(df[x_col].mean(), 2),
            "mean_y": round(df[y_col].mean(), 2),
            "correlation": correlation,
            "trend": trend,
            "outliers": len(df[(df[x_col] > df[x_col].mean() + 2 * df[x_col].std())])
        }

    except Exception as e:
        return {
            "mean_x": 0,
            "mean_y": 0,
            "correlation": 0.0,
            "trend": "could not be determined",
            "outliers": 0
        }
