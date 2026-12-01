# Implement CoRectron-L

Complete `CoRectron.update` in `/app/submission/policy.py`. Keep `make("CoRectron-L", c)` and the public float64 `.weight` interface. Implement cumulative residuals and the second-order update. The grader checks intermediate states with direct linear solves and checks recommendations on independent, action-only streams. Use `python /app/smoke.py CoRectron-L` for a public interface check.

Read `/app/paper-notes.md` for the paper citation, equations and interface. Work in `/app/submission/policy.py`. The grading runner imports this file and provides `contract`, NumPy and SciPy. Every policy instance begins at zero. A policy update receives only the lifted action residual.
