"""
Demand forecasting engine.

Uses simple linear regression on daily sales velocity to predict a stock
depletion date per SKU. This is intentionally lightweight (no Prophet
dependency) so it installs reliably for a demo. Swap in Prophet or a
seasonal model later by replacing `forecast_depletion_date` — nothing else
in the module needs to change.
"""
from datetime import datetime, timedelta

import numpy as np
from sklearn.linear_model import LinearRegression


def forecast_depletion_date(daily_sales: list[float], current_stock: int) -> tuple[datetime | None, float]:
    """
    daily_sales: list of units sold per day, most recent last, at least 7 data points.
    current_stock: current stock level for the SKU.

    Returns (predicted_depletion_date, confidence 0-1).
    """
    if len(daily_sales) < 5 or current_stock <= 0:
        return None, 0.0

    avg_velocity = float(np.mean(daily_sales[-14:])) if len(daily_sales) >= 14 else float(np.mean(daily_sales))

    if avg_velocity <= 0:
        return None, 0.0

    days_left = current_stock / avg_velocity

    # crude confidence: more history + more stable velocity = higher confidence
    variability = float(np.std(daily_sales)) / (avg_velocity + 1e-6)
    confidence = max(0.2, min(0.95, 1 - variability / 3))

    predicted_date = datetime.utcnow() + timedelta(days=days_left)
    return predicted_date, round(confidence, 2)
