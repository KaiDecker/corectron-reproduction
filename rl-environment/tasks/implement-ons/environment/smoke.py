"""A small public feedback stream for testing the submission interface."""

import argparse
import sys

sys.path.insert(0, "/app/submission")
sys.path.insert(0, "/app")
from policy import make
from contract import feedback_gradient, recommend

import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("method", choices=("CoRectron-L", "ONS", "OGD"))
    parser.add_argument("--coefficient", type=float, default=0.001)
    args = parser.parse_args()
    learner = make(args.method, args.coefficient)
    rng = np.random.default_rng(412)
    for index in range(8):
        context = rng.normal(size=10)
        context /= max(1.0, np.linalg.norm(context))
        chosen = recommend(learner.weight, context)
        expert = np.sort(rng.choice(10, size=5, replace=False)).tolist()
        learner.update(feedback_gradient(context, chosen, expert))
        print(index + 1, chosen, expert, f"weight norm {np.linalg.norm(learner.weight):.6g}")


if __name__ == "__main__":
    main()
