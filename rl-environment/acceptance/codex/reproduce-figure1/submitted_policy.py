"""Complete the required functions for the task in /app/instruction.md."""

import numpy as np
from scipy.stats import t

from contract import D, OGD


class CoRectron:
    def __init__(self, coefficient):
        self.coefficient = coefficient
        self.weight = np.zeros(D)
        self.A = 100.0 * coefficient * np.eye(D)
        self.inverse = np.eye(D) / (100.0 * coefficient)
        self.s = np.zeros(D)

    def update(self, gradient):
        gradient = np.asarray(gradient, dtype=float)
        inverse_gradient = self.inverse @ gradient
        denominator = 1.0 + gradient @ inverse_gradient
        self.inverse -= np.outer(inverse_gradient, inverse_gradient) / denominator
        self.A += np.outer(gradient, gradient)
        self.s += gradient
        self.weight = -(self.inverse @ self.s)


class ONS:
    def __init__(self, coefficient):
        self.coefficient = coefficient
        self.weight = np.zeros(D)
        self.A = 100.0 * coefficient * np.eye(D)
        self.inverse = np.eye(D) / (100.0 * coefficient)

    def update(self, gradient):
        h = 0.1 * np.asarray(gradient, dtype=float)
        inverse_h = self.inverse @ h
        denominator = 1.0 + h @ inverse_h
        self.inverse -= np.outer(inverse_h, inverse_h) / denominator
        self.A += np.outer(h, h)
        point = self.weight - 2.0 * (self.inverse @ h)
        self.weight = _project_with_inverse(self.inverse, point)


def project(metric, point):
    metric = np.asarray(metric, dtype=float)
    point = np.asarray(point, dtype=float)
    if np.linalg.norm(point) <= 1.0:
        return point.copy()
    eigenvalues, eigenvectors = np.linalg.eigh(metric)
    coordinates = eigenvectors.T @ point
    return _project_eigenvalues(eigenvalues, eigenvectors, coordinates)


def _project_eigenvalues(eigenvalues, eigenvectors, coordinates):
    inverse_eigenvalues = 1.0 / eigenvalues

    def norm_squared(multiplier):
        scaled = coordinates / (1.0 + multiplier * inverse_eigenvalues)
        return scaled @ scaled

    lower, upper = 0.0, 1.0
    while norm_squared(upper) > 1.0:
        upper *= 2.0
    for _ in range(60):
        midpoint = (lower + upper) / 2.0
        if norm_squared(midpoint) > 1.0:
            lower = midpoint
        else:
            upper = midpoint
    projected = coordinates / (1.0 + upper * inverse_eigenvalues)
    return eigenvectors @ projected


def _project_with_inverse(inverse, point):
    if np.linalg.norm(point) <= 1.0:
        return point
    eigenvalues, eigenvectors = np.linalg.eigh(inverse)
    coordinates = eigenvectors.T @ point
    return _project_eigenvalues(1.0 / eigenvalues, eigenvectors, coordinates)


def make(method, coefficient):
    return {"CoRectron-L": CoRectron, "ONS": ONS, "OGD": OGD}[method](coefficient)


def design():
    return {
        "methods": ["CoRectron-L", "ONS", "OGD"],
        "coefficients": [0.001, 0.01, 0.1, 1, 10, 100, 1000],
        "seeds": list(range(10)),
        "rounds": 10000,
        "n": 10,
        "p": 10,
        "m": 5,
        "feedback": "optimal-action",
    }


def summarize(rows):
    protocol = design()
    methods = {}
    for method in protocol["methods"]:
        grid = []
        for coefficient in protocol["coefficients"]:
            values = np.asarray(
                [row["final_regret"] for row in rows
                 if row["method"] == method and row["coefficient"] == coefficient],
                dtype=float,
            )
            count = len(values)
            mean = float(np.mean(values))
            margin = float(t.ppf(0.975, count - 1) * np.std(values, ddof=1) / np.sqrt(count))
            grid.append({
                "coefficient": coefficient,
                "mean": mean,
                "ci95": [mean - margin, mean + margin],
            })
        methods[method] = {
            "grid": grid,
            "best": min(grid, key=lambda entry: (entry["mean"], entry["coefficient"])),
        }

    best_corectron = methods["CoRectron-L"]["best"]
    best_ons = methods["ONS"]["best"]
    best_ogd = methods["OGD"]["best"]
    ratios = {
        "ONS": best_corectron["mean"] / best_ons["mean"],
        "OGD": best_corectron["mean"] / best_ogd["mean"],
    }
    corectron_ci = best_corectron["ci95"]
    ons_ci = best_ons["ci95"]
    overlap = max(corectron_ci[0], ons_ci[0]) <= min(corectron_ci[1], ons_ci[1])
    if ratios["ONS"] > 0.6 or ratios["OGD"] > 0.6 or overlap:
        verdict = "Falsified"
    elif ratios["ONS"] < 0.5 and ratios["OGD"] < 0.5:
        verdict = "Verified"
    else:
        verdict = "Inconclusive"
    return {"methods": methods, "ratios": ratios, "verdict": verdict}
