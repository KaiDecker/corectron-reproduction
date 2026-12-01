"""Public dimensions, action oracle, and OGD baseline for the Harbor tasks."""

import numpy as np

N = P = 10
D = N * P
M = 5
SCALE = 1 / np.sqrt(N)


def recommend(weight, context):
    scores = np.asarray(weight).reshape(N, P) @ context
    indices = np.argsort(scores, kind="stable")[-M:]
    return np.sort(indices).tolist()


def feedback_gradient(context, chosen, expert):
    residual = np.zeros(N)
    residual[chosen] += SCALE
    residual[expert] -= SCALE
    return np.outer(residual, context).ravel()


class OGD:
    def __init__(self, coefficient):
        self.weight = np.zeros(D)
        self.step = 0.02 / coefficient

    def update(self, gradient):
        candidate = self.weight - self.step * gradient
        self.weight = candidate / max(1.0, np.linalg.norm(candidate))
