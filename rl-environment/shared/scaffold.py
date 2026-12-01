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

    def update(self, gradient):
        raise NotImplementedError("Implement the ONS update")


def project(metric, point):
    raise NotImplementedError("Implement the Mahalanobis projection")


def make(method, coefficient):
    return {"CoRectron-L": CoRectron, "ONS": ONS, "OGD": OGD}[method](coefficient)


def design():
    raise NotImplementedError("Return the full Figure 1 experiment protocol")


def summarize(rows):
    raise NotImplementedError("Aggregate the experiment rows")
