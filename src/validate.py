"""Numerical and interaction checks to run before timing or the formal sweep."""

from itertools import combinations
import unittest

from .experiment import check_threads, run_sequence
from .learners import CoRectron, OGD, ONS, lifted_residual, mahalanobis_ball
from .linear_env import ACTION_SCALE, D, M, N, P, LinearSequence, clip_context, select_action

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal
from scipy.optimize import minimize


class CorrectnessChecks(unittest.TestCase):
    def test_action_oracle_and_diameter(self):
        actions = np.zeros((252, N))
        for index, items in enumerate(combinations(range(N), M)):
            actions[index, list(items)] = ACTION_SCALE
        assert_allclose(np.linalg.norm(actions[0] - actions[-1]), 1.0)
        assert_allclose(np.linalg.norm(actions, axis=1), np.sqrt(0.5))
        rng = np.random.default_rng(71)
        for scores in rng.integers(-4, 5, size=(100, N)):
            recommendation = select_action(scores)
            assert_allclose(recommendation @ scores, (actions @ scores).max(), atol=1e-14)
            ranked = sorted(range(N), key=lambda i: (scores[i], i))
            assert_array_equal(np.where(recommendation)[0], sorted(ranked[-M:]))
        assert_array_equal(np.where(select_action(np.zeros(N)))[0], np.arange(5, 10))

    def test_generation_lifting_and_regret(self):
        raw_inside = np.full(P, 0.1)
        assert_array_equal(clip_context(raw_inside), raw_inside)
        assert_allclose(np.linalg.norm(clip_context(np.ones(P))), 1.0)
        sequence = LinearSequence(3, 256)
        assert sequence.input_sha256 == LinearSequence(3, 256).input_sha256
        assert sequence.input_sha256 != LinearSequence(4, 256).input_sha256
        rng = np.random.default_rng(3)
        weight = rng.normal(size=(N, P))
        weight /= np.linalg.norm(weight)
        raw_contexts = rng.normal(size=(len(sequence), P))
        expected_contexts = raw_contexts / np.maximum(1.0, np.linalg.norm(raw_contexts, axis=1, keepdims=True))
        assert_allclose(np.linalg.norm(sequence._preference, ord="fro"), 1.0)
        assert_allclose(sequence._preference, weight, rtol=1e-14, atol=1e-15)
        regret_from_residuals = 0.0
        fixed = select_action(np.zeros(N))
        for index in range(len(sequence)):
            context = sequence.context(index)
            feedback = sequence.feedback(index)
            assert_allclose(context, expected_contexts[index], rtol=1e-14, atol=1e-15)
            assert not context.flags.writeable and not feedback.flags.writeable
            scores = weight @ context
            expected = (np.sort(scores)[-M:].sum() - scores[np.flatnonzero(fixed)].sum()) * ACTION_SCALE
            assert_allclose(sequence.regret(index, fixed), expected, atol=1e-14)
            assert sequence.regret(index, fixed) >= -1e-14
            assert sequence.regret(index, feedback) == 0.0
            regret_from_residuals -= weight.ravel() @ lifted_residual(context, fixed, feedback)

        class FixedLearner:
            def recommend(self, context):
                assert context.shape == (P,)
                assert not hasattr(self, "feedback_pending")
                self.feedback_pending = True
                return fixed

            def update(self, context, recommendation, feedback):
                assert self.feedback_pending
                del self.feedback_pending
                assert recommendation is fixed
                assert np.count_nonzero(feedback) == M

        curve, _, _ = run_sequence(sequence, FixedLearner())
        assert np.all(np.diff(curve) >= -1e-14)
        assert_allclose(curve[-1], regret_from_residuals, atol=1e-12)

    def test_mahalanobis_against_constructed_kkt_and_slsqp(self):
        rng = np.random.default_rng(731)
        max_stationarity = max_reference_error = max_norm_error = 0.0
        for dimension in (2, 7, D):
            for condition in (3.0, 100.0, 1000.0):
                basis, _ = np.linalg.qr(rng.normal(size=(dimension, dimension)))
                metric = (basis * np.geomspace(1.0, condition, dimension)) @ basis.T
                inside = np.zeros(dimension)
                assert mahalanobis_ball(metric, inside)[0] is inside
                expected = rng.normal(size=dimension)
                expected /= np.linalg.norm(expected)
                expected_multiplier = 1.7
                candidate = expected + expected_multiplier * np.linalg.solve(metric, expected)
                result, multiplier = mahalanobis_ball(metric, candidate)
                assert_allclose(result, expected, atol=1e-11)
                assert_allclose(multiplier, expected_multiplier, rtol=1e-10)
                assert np.linalg.norm(result - candidate / np.linalg.norm(candidate)) > 1e-5
                stationarity = np.linalg.norm(metric @ (result - candidate) + multiplier * result)
                assert stationarity < 1e-10
                max_stationarity = max(max_stationarity, stationarity)
                max_norm_error = max(max_norm_error, abs(np.linalg.norm(result) - 1))
                if dimension == D:
                    continue

                def objective(point):
                    error = point - candidate
                    return float(error @ metric @ error / 2.0)

                reference = minimize(lambda point: objective(point) / condition, inside, method="SLSQP",
                                     jac=lambda point: metric @ (point - candidate) / condition,
                                     constraints=dict(type="ineq", fun=lambda point: 1.0 - point @ point,
                                                      jac=lambda point: -2.0 * point),
                                     options=dict(ftol=1e-12, maxiter=300))
                assert reference.success, reference.message
                assert_allclose(reference.x, result, atol=2e-6)
                assert_allclose(objective(reference.x), objective(result), atol=1e-9)
                max_reference_error = max(max_reference_error, np.linalg.norm(reference.x - result))
        print(f"Mahalanobis max KKT residual={max_stationarity:.3e}, norm error={max_norm_error:.3e}, "
              f"SLSQP point distance={max_reference_error:.3e}", flush=True)

    def test_learner_updates_against_direct_solves(self):
        sequence = LinearSequence(0, 200)
        for coefficient in (0.001, 1.0, 1000.0):
            regularizer = 100.0 * coefficient
            corectron, ons, ogd = CoRectron(regularizer), ONS(regularizer), OGD(0.02 / coefficient)
            for learner in (corectron, ons, ogd):
                assert_array_equal(learner.weight, np.zeros(D))
            core_curvature = np.eye(D) * regularizer
            ons_curvature = np.eye(D) * regularizer
            residual_sum = np.zeros(D)
            for index in range(len(sequence)):
                context, feedback = sequence.context(index), sequence.feedback(index)
                core_action = corectron.recommend(context)
                gradient = np.multiply((core_action - feedback)[:, None], context[None, :]).ravel()
                core_curvature += np.outer(gradient, gradient)
                residual_sum += gradient
                corectron.update(context, core_action, feedback)
                assert_allclose(corectron.weight, -np.linalg.solve(core_curvature, residual_sum), atol=2e-11)

                ons_action = ons.recommend(context)
                gradient = np.kron(ons_action - feedback, context) * 0.1
                ons_curvature += np.outer(gradient, gradient)
                candidate = ons.weight - np.linalg.solve(ons_curvature, gradient) / 0.5
                ons.update(context, ons_action, feedback)
                assert_allclose(ons.curvature, ons_curvature, atol=2e-12)
                if np.linalg.norm(candidate) <= 1.0:
                    assert_allclose(ons.weight, candidate, atol=2e-11)
                else:
                    assert_allclose(np.linalg.norm(ons.weight), 1.0, atol=1e-10)
                    force = ons_curvature @ (candidate - ons.weight)
                    multiplier = ons.weight @ force
                    assert multiplier > -1e-12
                    assert_allclose(multiplier * ons.weight, force, atol=2e-11)

                ogd_action = ogd.recommend(context)
                candidate = ogd.weight - np.kron(ogd_action - feedback, context) * (0.02 / coefficient)
                if np.linalg.norm(candidate) > 1.0:
                    candidate /= np.linalg.norm(candidate)
                ogd.update(context, ogd_action, feedback)
                assert_allclose(ogd.weight, candidate, atol=1e-14)
            if coefficient == 0.001:
                assert ons.projections > 0


if __name__ == "__main__":
    print(f"Numerical libraries: {check_threads()}", flush=True)
    unittest.main(verbosity=2)
