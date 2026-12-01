"""Run submitted code as a one-way recipient of observations and feedback."""

import importlib.util
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from contract import feedback_gradient, recommend


def load_policy():
    spec = importlib.util.spec_from_file_location("policy", ROOT / "policy.py")
    policy = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(policy)
    return policy


def main():
    policy = load_policy()
    learners = []
    context = chosen = None
    for line in sys.stdin:
        message = json.loads(line)
        operation = message["operation"]
        if operation == "configure":
            learners = [policy.make(method, coefficient) for method, coefficient in message["grid"]]
            context = chosen = None
            result = "ready"
        elif operation == "round":
            if context is not None:
                for learner, action in zip(learners, chosen, strict=True):
                    learner.update(feedback_gradient(context, action, message["feedback"]))
            if message["context"] is None:
                result = "complete"
            else:
                context = np.array(message["context"], dtype=float)
                chosen = [recommend(learner.weight, context) for learner in learners]
                result = chosen
        elif operation == "update":
            learner = learners[0]
            learner.update(np.array(message["gradient"], dtype=float))
            result = np.asarray(learner.weight).tolist()
        elif operation == "project":
            result = np.asarray(policy.project(np.array(message["metric"]), np.array(message["point"]))).tolist()
        elif operation == "design":
            result = policy.design()
        elif operation == "summary":
            result = policy.summarize(message["rows"])
        else:
            raise ValueError(f"Unknown operation {operation}")
        print(json.dumps(result, allow_nan=False, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main()
