"""Oracle adapter for the independent release's mathematical update helpers."""

import numpy as np
from scipy.stats import t

from contract import D, OGD
from scipy.optimize import brentq


def update_inverse(inverse, gradient):
    """Maintain (A + g g^T)^(-1) and return its product with g."""
    direction = inverse @ gradient
    denominator = 1.0 + gradient @ direction
    inverse -= np.outer(direction, direction) / denominator
    return direction / denominator


def mahalanobis_ball(metric, candidate):
    """Project onto the unit ball in an SPD norm via the KKT secular equation."""
    norm = np.linalg.norm(candidate)
    if norm <= 1.0:
        return candidate, 0.0
    eigenvalues, basis = np.linalg.eigh(metric)
    if eigenvalues[0] <= 0.0:
        raise FloatingPointError("Mahalanobis metric must be positive definite")
    coordinates = basis.T @ candidate
    rhs = eigenvalues * coordinates

    def residual(multiplier):
        point = rhs / (eigenvalues + multiplier)
        return float(point @ point) - 1.0

    # For multiplier = lambda_max * (||y|| - 1), each coordinate contracts
    # at least by 1/||y||. A looser bracket absorbs floating-point error.
    high = eigenvalues[-1] * norm
    multiplier = brentq(residual, 0.0, high, xtol=1e-14) if residual(0.0) > 0.0 else 0.0
    point = basis @ (rhs / (eigenvalues + multiplier))
    if abs(np.linalg.norm(point) - 1.0) > 1e-10:
        raise FloatingPointError("Mahalanobis solution failed the unit-ball tolerance")
    return point, multiplier

METHODS = ("CoRectron-L", "ONS", "OGD")
COEFFICIENTS = (0.001, 0.01, 0.1, 1.0, 10.0, 100.0, 1000.0)


class CoRectron:
    def __init__(self, coefficient):
        self.weight = np.zeros(D)
        self.inverse = np.eye(D) / (100 * coefficient)
        self.cumulative = np.zeros(D)

    def update(self, gradient):
        if np.any(gradient):
            update_inverse(self.inverse, gradient)
            self.cumulative += gradient
            self.weight = -(self.inverse @ self.cumulative)


class ONS:
    def __init__(self, coefficient):
        self.weight = np.zeros(D)
        self.metric = np.eye(D) * (100 * coefficient)
        self.inverse = np.eye(D) / (100 * coefficient)

    def update(self, gradient):
        if np.any(gradient):
            scaled = 0.1 * gradient
            self.metric += np.outer(scaled, scaled)
            point = self.weight - update_inverse(self.inverse, scaled) / 0.5
            self.weight = project(self.metric, point)


def project(metric, point):
    return mahalanobis_ball(metric, point)[0]


def make(method, coefficient):
    return {"CoRectron-L": CoRectron, "ONS": ONS, "OGD": OGD}[method](coefficient)


def design():
    return dict(methods=list(METHODS), coefficients=list(COEFFICIENTS), seeds=list(range(10)),
                rounds=10_000, n=10, p=10, m=5, feedback="optimal-action")


def summarize(rows):
    methods = {}
    for method in METHODS:
        grid = []
        for coefficient in COEFFICIENTS:
            values = np.array([record["final_regret"] for record in rows if
                               record["method"] == method and record["coefficient"] == coefficient])
            mean = float(values.mean())
            margin = float(t.ppf(0.975, len(values) - 1) * values.std(ddof=1) / np.sqrt(len(values)))
            grid.append(dict(coefficient=coefficient, mean=mean, ci95=[mean - margin, mean + margin]))
        best = min(grid, key=lambda entry: (entry["mean"], entry["coefficient"]))
        methods[method] = dict(grid=grid, best=best)
    corectron, ons, ogd = [methods[name]["best"] for name in METHODS]
    ratios = {"ONS": corectron["mean"] / ons["mean"], "OGD": corectron["mean"] / ogd["mean"]}
    overlap = not (corectron["ci95"][1] < ons["ci95"][0] or ons["ci95"][1] < corectron["ci95"][0])
    if overlap or max(ratios.values()) > 0.6:
        verdict = "Falsified"
    elif max(ratios.values()) < 0.5:
        verdict = "Verified"
    else:
        verdict = "Inconclusive"
    return dict(methods=methods, ratios=ratios, verdict=verdict)
