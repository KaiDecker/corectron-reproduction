# Implement and Validate ONS

Complete `ONS.update` and `project(metric, point)` in `/app/submission/policy.py`. Keep `make("ONS", c)` and the public float64 `.weight` interface. `project` must support arbitrary SPD metrics in the supplied dimension and preserve interior points. Validate it on a non-isotropic active case of your own. The private verifier checks weights against direct solves, evaluates standalone projections and forces active ONS updates. Use `python /app/smoke.py ONS` for a public interface check.

Read `/app/paper-notes.md` for the paper citation, equations and interface. Work in `/app/submission/policy.py`. The grading runner imports this file and provides `contract`, NumPy and SciPy. Every policy instance begins at zero. A policy update receives only the lifted action residual.
