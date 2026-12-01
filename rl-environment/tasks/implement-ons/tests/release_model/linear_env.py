"""Synthetic linear setting in Appendix H.1 of arXiv:2603.20826v2."""

import hashlib

import numpy as np

N = P = 10
M = 5
D = N * P
ACTION_SCALE = 1.0 / np.sqrt(10.0)


def select_action(scores):
    """Return the normalized top-m action, preferring larger indices on ties."""
    selected = np.argsort(scores, kind="stable")[-M:]
    action = np.zeros(N)
    action[selected] = ACTION_SCALE
    return action


def clip_context(raw):
    return raw / max(1.0, np.linalg.norm(raw))


class LinearSequence:
    """Evaluator-owned synthetic sequence. Exposes only context and action feedback."""

    def __init__(self, seed, horizon):
        rng = np.random.default_rng(seed)
        preference = rng.standard_normal((N, P))
        self._preference = preference / np.linalg.norm(preference, ord="fro")
        self._contexts = np.empty((horizon, P))
        self._utilities = np.empty((horizon, N))
        self._actions = np.empty((horizon, N))
        for index in range(horizon):
            context = clip_context(rng.standard_normal(P))
            utilities = self._preference @ context
            self._contexts[index] = context
            self._utilities[index] = utilities
            self._actions[index] = select_action(utilities)
        fingerprint = hashlib.sha256()
        for array in (self._preference, self._contexts, self._utilities, self._actions):
            array.flags.writeable = False
            fingerprint.update(array.astype("<f8", copy=False).tobytes(order="C"))
        self.input_sha256 = fingerprint.hexdigest()

    def __len__(self):
        return len(self._contexts)

    def context(self, index):
        return self._contexts[index]

    def feedback(self, index):
        return self._actions[index]

    def regret(self, index, recommendation):
        utility = self._utilities[index]
        return float(utility @ (self._actions[index] - recommendation))
