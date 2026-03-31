import json
import os
import matplotlib.pyplot as plt
import numpy as np

def load_quality_model(filepath="quality-model.json"):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    full_path = os.path.join(base_dir, filepath)
    with open(full_path, 'r') as f:
        return json.load(f)

_QUALITY_MODEL = None

def get_quality_model():
    global _QUALITY_MODEL
    if _QUALITY_MODEL is None:
        _QUALITY_MODEL = load_quality_model()
    return _QUALITY_MODEL

def polyval(coefficients, x):
    """
    Calculate polynomial value.
    coefficients: List of coefficients.
    x: The value to evaluate for.

    The first coefficient is the lowest power, the last is the highest.
    """
    res = 0
    for index, el in enumerate(coefficients):
        res += el * (x ** index)
    return res

def evaluate_metric(metric, value):
    """
    Evaluate a metric against the quality model.
    """
    try:
        value = float(value)
    except (ValueError, TypeError):
        return 0

    quality_model = get_quality_model()

    if metric not in quality_model:
        return 0

    coefficients = quality_model[metric]
    # Reversing the list implies the original list is [highest_power, ..., lowest_power].
    reversed_coefficients = list(coefficients)
    reversed_coefficients.reverse()

    poly_res = polyval(reversed_coefficients, value)

    # Clamping
    if poly_res > 1:
        poly_res = 1
    elif poly_res < 0:
        poly_res = 0

    return round(poly_res, 2)


if __name__ == "__main__":
    quality_model = get_quality_model()

    # Setup subplots based on number of metrics
    metrics = list(quality_model.keys())
    num_metrics = len(metrics)

    upper_bounds = {
        "loc": 100,
        "lloc": 100,
        "commentDensity": 1,
        "cyclomaticComplexity": 20,
        "nestingLevel": 10,
        "nestingLevelNLE": 10,
        "ad": 1,
        "halstead_n1": 40,
        "halstead_n2": 60,
        "halstead_N1": 100,
        "halstead_N2": 100,
        "halstead_length": 200,
        "halstead_vocabulary": 100,
        "halstead_volume": 500,
        "halstead_difficulty": 50,
        "halstead_effort": 50000,
        "halstead_bugs": 1,
        "halstead_time": 300,
        "maintainabilityIndexClassicRaw": 171,
    }

    for metric in metrics:
        upper_bound = 100
        if metric in upper_bounds:
             upper_bound = upper_bounds[metric]

        # Generate x values
        x_values = np.linspace(0, upper_bound, 100)
        y_values = [evaluate_metric(metric, x) for x in x_values]

        plt.figure(figsize=(6, 4))
        plt.plot(x_values, y_values)
        plt.title(metric)
        plt.xlabel("Value")
        plt.ylabel("Score")
        plt.ylim(-0.1, 1.1)
        plt.grid(True)
        plt.show()
