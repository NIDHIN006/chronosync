import numpy as np
import pandas as pd
from scipy.optimize import curve_fit

def cosinor_func(time_min, mesor, amplitude, acrophase_shift):
    period = 1440.0
    omega = 2 * np.pi / period
    return mesor + amplitude * np.cos(omega * (time_min - acrophase_shift))

def to_minutes(timestamps):
    ts = pd.to_datetime(timestamps)
    return ts.dt.hour * 60 + ts.dt.minute + ts.dt.second / 60

def analyze_circadian(timestamps, values):
    x = to_minutes(pd.Series(timestamps))
    y = np.array(values, dtype=float)
    mesor0 = float(np.mean(y))
    amplitude0 = float((np.max(y) - np.min(y)) / 2)
    acrophase0 = float(x.iloc[np.argmax(y)])
    p0 = [mesor0, amplitude0, acrophase0]
    popt, _ = curve_fit(cosinor_func, x, y, p0=p0, maxfev=10000)
    mesor, amplitude, acrophase = [float(v) for v in popt]
    y_pred = cosinor_func(x, *popt)
    rmse = float(np.sqrt(np.mean((y - y_pred) ** 2)))
    return {
        "mesor": mesor,
        "amplitude": amplitude,
        "acrophase": acrophase,
        "rmse": rmse,
        "chronotype": classify_chronotype(acrophase)
    }

def classify_chronotype(acrophase_min: float) -> str:
    if acrophase_min < 480:
        return "Morning Type"
    if acrophase_min < 960:
        return "Intermediate Type"
    return "Evening Type"


