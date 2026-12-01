"""Complete the required functions for the task in /app/instruction.md."""

import numpy as np

from contract import D, OGD


class CoRectron:
    def __init__(self, coefficient):
        self.coefficient = coefficient
        self.weight = np.zeros(D)

    def update(self, gradient):
        raise NotImplementedError("Implement the CoRectron-L update")


class ONS:
    def __init__(self, coefficient):
        self.coefficient = coefficient
        self.weight = np.zeros(D)
        self.metric = 100.0 * coefficient * np.eye(D, dtype=np.float64)

    def update(self, gradient):
        scaled_gradient = 0.1 * np.asarray(gradient, dtype=np.float64)
        self.metric += np.outer(scaled_gradient, scaled_gradient)
        unconstrained = self.weight - 2.0 * np.linalg.solve(self.metric, scaled_gradient)
        self.weight = project(self.metric, unconstrained)


def project(metric, point):
    metric = np.asarray(metric, dtype=np.float64)
    point = np.asarray(point, dtype=np.float64)
    if np.linalg.norm(point) <= 1.0:
        return point.copy()

    eigenvalues, eigenvectors = np.linalg.eigh(metric)
    coordinates = eigenvectors.T @ point

    def projected_norm(multiplier):
        return np.linalg.norm((eigenvalues / (eigenvalues + multiplier)) * coordinates)

    lower = 0.0
    upper = max(1.0, float(np.max(eigenvalues)))
    while projected_norm(upper) > 1.0:
        upper *= 2.0

    for _ in range(100):
        midpoint = (lower + upper) / 2.0
        if projected_norm(midpoint) > 1.0:
            lower = midpoint
        else:
            upper = midpoint

    multiplier = (lower + upper) / 2.0
    projected_coordinates = (eigenvalues / (eigenvalues + multiplier)) * coordinates
    return eigenvectors @ projected_coordinates


def make(method, coefficient):
    return {"CoRectron-L": CoRectron, "ONS": ONS, "OGD": OGD}[method](coefficient)


def design():
    raise NotImplementedError("Return the full Figure 1 experiment protocol")


def summarize(rows):
    raise NotImplementedError("Aggregate the experiment rows")
