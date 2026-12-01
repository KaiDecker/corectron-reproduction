"""Learners use context and two actions to form the lifted residual."""

from time import perf_counter

import numpy as np
from scipy.optimize import brentq

from .linear_env import D, N, P, select_action


def lifted_residual(context, recommendation, feedback):
    return np.outer(recommendation - feedback, context).reshape(D)


def update_inverse(inverse, gradient):
    """Maintain (A + g g^T)^(-1) and return its product with g."""
    direction = inverse @ gradient
    denominator = 1.0 + gradient @ direction
    inverse -= np.outer(direction, direction) / denominator
    return direction / denominator


def euclidean_ball(candidate):
    return candidate / max(1.0, np.linalg.norm(candidate))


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


class LinearLearner:
    def __init__(self):
        self.weight = np.zeros(D)
        self.projections = 0
        self.projection_seconds = 0.0

    def recommend(self, context):
        scores = self.weight.reshape(N, P) @ context
        return select_action(scores)


class CoRectron(LinearLearner):
    def __init__(self, regularizer):
        super().__init__()
        self.inverse = np.eye(D) / regularizer
        self.residual_sum = np.zeros(D)

    def update(self, context, recommendation, feedback):
        if np.array_equal(recommendation, feedback):
            return
        gradient = lifted_residual(context, recommendation, feedback)
        update_inverse(self.inverse, gradient)
        self.residual_sum += gradient
        self.weight = -(self.inverse @ self.residual_sum)


class ONS(LinearLearner):
    def __init__(self, epsilon, eta_sur=0.1, gamma=0.5):
        super().__init__()
        self.curvature = epsilon * np.eye(D)
        self.inverse = np.eye(D) / epsilon
        self.eta_sur = eta_sur
        self.gamma = gamma

    def update(self, context, recommendation, feedback):
        if np.array_equal(recommendation, feedback):
            return
        gradient = self.eta_sur * lifted_residual(context, recommendation, feedback)
        self.curvature += np.outer(gradient, gradient)
        step = update_inverse(self.inverse, gradient) / self.gamma
        candidate = self.weight - step
        if np.linalg.norm(candidate) > 1.0:
            start = perf_counter()
            candidate, _ = mahalanobis_ball(self.curvature, candidate)
            self.projection_seconds += perf_counter() - start
            self.projections += 1
        self.weight = candidate


class OGD(LinearLearner):
    def __init__(self, step_size):
        super().__init__()
        self.step_size = step_size

    def update(self, context, recommendation, feedback):
        if np.array_equal(recommendation, feedback):
            return
        gradient = lifted_residual(context, recommendation, feedback)
        self.weight = euclidean_ball(self.weight - self.step_size * gradient)
