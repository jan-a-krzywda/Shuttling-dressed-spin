"""Displacement of the coherence maximum in the coarse-grained model (App. B).

Stationary landscape T2*(x_n) is an input (illustrative, gradient-derived,
T2* ~ 1/|grad w| with a minimum gradient at the fifth of ten segments).
A qubit shuttled over M ~ d segments has

    T2sh(M) = M * ( sum_{i<=M} T2*_i^(-alpha) )^(-1/alpha),        (App. B)

with a common exponent alpha. For alpha = 2 (quasi-static noise) the averaging
gain M^(1-1/alpha) moves the maximum to larger d; dynamical decoupling lowers
the effective alpha and moves it back. Every curve is normalized to its own
maximum, so only the position of the maximum is compared.
"""
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

figures_path = Path(__file__).resolve().parent.parent / "figures"
figures_path.mkdir(exist_ok=True)

# stationary landscape, peaked at the fifth segment (input to the model)
T_stat = np.array([0.30, 0.40, 0.50, 0.70, 1.00, 0.70, 0.50, 0.35, 0.25, 0.20])
M = np.arange(1, len(T_stat) + 1)


def shuttled(alpha):
    """T2sh(M) of the coarse-grained model, normalized to its maximum."""
    t = np.array([m * np.sum(T_stat[:m] ** (-alpha)) ** (-1.0 / alpha) for m in M])
    return t / t.max()


curves = [
    (r"Stationary $T_2^*(x_n)$", T_stat / T_stat.max(), "k", "s"),
    (r"Shuttled, $\alpha=2$ (no DD)", shuttled(2.0), "tab:red", "o"),
    (r"Shuttled, $\alpha=1.5$", shuttled(1.5), "tab:orange", "o"),
    (r"Shuttled, $\alpha=1$ (with DD)", shuttled(1.0), "tab:olive", "o"),
]

fig, ax = plt.subplots(figsize=(5.0, 3.2))

for label, y, color, marker in curves:
    ax.plot(M, y, "-", marker=marker, ms=4, color=color, label=label)
    imax = np.argmax(y)
    # open circle and label mark the position of the maximum
    ax.plot(M[imax], y[imax], "o", ms=10, mfc="none", mec=color, mew=1.5)
    ax.text(M[imax], y[imax] + 0.07, f"{M[imax]}", color=color, fontsize=10,
            ha="center", va="bottom")

ax.set_xlabel(r"Segments visited $M\ (\propto d)$")
ax.set_ylabel(r"Normalized coherence time")
ax.set_xticks(M)
ax.set_xlim(0.5, 10.5)
ax.set_ylim(0.1, 1.55)
ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
ax.grid(True, linestyle="--", alpha=0.5)
ax.legend(ncol=2, frameon=False, loc="upper center", fontsize=9,
          bbox_to_anchor=(0.5, 1.03), columnspacing=1.0, handlelength=1.6)

fig.tight_layout()
fig.savefig(figures_path / "fig08.pdf")
print("Saved", figures_path / "fig08.pdf")
