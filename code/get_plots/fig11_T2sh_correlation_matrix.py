"""
Inferring the full spatial correlation matrix r(x_n, x_m) from shuttling data.

Instead of assuming a stationary, translation-invariant correlation
r(Δx)=exp(-|x_n-x_m|/lambda_c) (a single correlation length), we treat the
correlation matrix as a general *non-stationary*, symmetric NxN object:

    C_ij = r(x_i, x_j),   C_ii = 1,   C_ij = C_ji,   C_ij in [-1, 1].

The free entries (upper triangle) are fit by regularized least squares so that
the effective-decay model
    chi(t) = sum_ij C_ij (t/(T_i N))^(a_i/2) (t/(T_j N))^(a_j/2),  chi(t*)=1
(correlation_fun.calculate_chi_with_background_corrected) reproduces the
*measured* Ramsey shuttling T2^sh(d) curve when positions are accumulated.

The per-position stationary T_i, alpha_i come from the chi1 two-point data.
The problem is underdetermined (N(N-1)/2 unknowns >> #measurements), so two
regularizers keep it well posed (weights exposed at top):
  * smoothness  : penalizes differences between neighboring matrix entries,
  * shrinkage   : pulls off-diagonal entries toward 0 (uncorrelated default).

For reference the fixed-lambda_c exponential family is shown faintly behind the
fitted prediction.

Layout (2x2): top = T2^sh(d) fit, high (left, red) | low (right, blue);
bottom = inferred correlation matrix r(x_n, x_m) heatmap, high | low.
"""

import sys
import pickle
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib import cm
from matplotlib.colors import LogNorm
from scipy.optimize import least_squares
from scipy.interpolate import interp1d

# --- paths ---
processed_data_path = Path(__file__).resolve().parent.parent / "processed_data"
figures_path = Path(__file__).resolve().parent.parent / "figures"
figures_path.mkdir(exist_ok=True)

common_path = Path(__file__).resolve().parent.parent / "common_scripts"
if str(common_path) not in sys.path:
    sys.path.insert(0, str(common_path))
import correlation_fun

# --- fixed-lambda_c family shown as faint context (nm) ---
lambda_cs = [1, 25, 100, 500]

# --- regularization weights for the matrix inversion ---
W_SMOOTH = 0.4    # smoothness: neighbor total-variation penalty
W_SHRINK = 0.15   # shrinkage: pull off-diagonal entries toward 0

# the matrix inversion is slow (~min for low field); cache the result
FORCE_REFIT = False
cache_dir = processed_data_path / "fig4"

# background parameters (same as processing notebook: effectively no background)
T0 = 9999999
alpha0 = 2


# ---------------------------------------------------------------------------
# data loading
# ---------------------------------------------------------------------------
def load_two_point(field):
    """chi1 stationary data: (x [nm], T2 [ns], alpha)."""
    filename = "fig23_high_75mV.pkl" if field == "high" else "fig23_low.pkl"
    with open(processed_data_path / "fig2_3" / filename, "rb") as f:
        d = pickle.load(f)
    chi1 = d["chi1"] if isinstance(d, dict) else d
    x = np.array([p["x"] for p in chi1])
    T2 = np.array([p["T2"] for p in chi1])
    alpha = np.clip(np.array([p["n"] for p in chi1]), 1, 2)
    order = np.argsort(x)
    return x[order], T2[order], alpha[order]


def load_experimental(field):
    """Measured Ramsey shuttling curve: (distance [nm], T2 [ns], T2_err [ns])."""
    filename = "shuttling_high.pkl" if field == "high" else "shuttling_low.pkl"
    with open(processed_data_path / "fig4" / filename, "rb") as f:
        d = pickle.load(f)
    ramsey = [r for r in d["Ramsey"] if r is not None]
    dx = np.array([r["dx"] for r in ramsey])
    T2 = np.array([r["Decay time"] for r in ramsey])
    T2_err = np.array([r["Decay time_err"] for r in ramsey])
    order = np.argsort(dx)
    return dx[order], T2[order], T2_err[order]


# ---------------------------------------------------------------------------
# effective-decay model
# ---------------------------------------------------------------------------
def exp_corr_matrix(positions, lambda_c):
    positions = np.asarray(positions)
    return np.exp(-np.abs(positions[:, None] - positions[None, :]) / lambda_c)


def predicted_T2sh(x, T2, alpha, C_full):
    """
    Effective T2^sh vs accumulated distance, using leading submatrices of the
    full correlation matrix C_full. Mirrors the notebook's cell-18 loop.
    """
    T2_est, x_est = [], []
    for N in range(2, min(len(x), 30)):
        k = N + 1
        t_star, _ = correlation_fun.calculate_chi_with_background_corrected(
            T2[:k], alpha[:k], N, C_full[:k, :k], T0, alpha0
        )
        T2_est.append(t_star)
        x_est.append(x[N - 1] + (x[2] - x[1]) / 2 if N > 2 else x[N - 1])
    return np.array(x_est), np.array(T2_est)


# ---------------------------------------------------------------------------
# inverse problem: fit the symmetric correlation matrix to measured T2^sh
# ---------------------------------------------------------------------------
def _tri_to_matrix(params, n):
    """Symmetric n x n matrix, unit diagonal, off-diagonal = tanh(params)."""
    C = np.eye(n)
    iu = np.triu_indices(n, k=1)
    vals = np.tanh(params)          # keep entries in (-1, 1)
    C[iu] = vals
    C[(iu[1], iu[0])] = vals        # symmetry: r_nm = r_mn
    return C


def fit_correlation_matrix(field, w_smooth=W_SMOOTH, w_shrink=W_SHRINK):
    """
    Infer the non-stationary symmetric correlation matrix r(x_n, x_m) that makes
    the effective model reproduce the measured Ramsey shuttling T2^sh(d).

    Returns (C, x_positions, x_fit, T2_fit, T2_target).
    """
    cache = cache_dir / f"inferred_corr_{field}.pkl"
    if cache.exists() and not FORCE_REFIT:
        with open(cache, "rb") as f:
            r = pickle.load(f)
        return r["C"], r["x"], r["x_fit"], r["T2_fit"], r["T2_target"]

    x, T2, alpha = load_two_point(field)
    n = len(x)

    dx_e, T2_e, _ = load_experimental(field)
    # measured T2^sh interpolated onto the distances produced by the model
    f_meas = interp1d(dx_e, T2_e, kind="linear", fill_value="extrapolate")

    iu = np.triu_indices(n, k=1)

    def residuals(params):
        C = _tri_to_matrix(params, n)
        x_fit, T2_fit = predicted_T2sh(x, T2, alpha, C)
        target = f_meas(x_fit)
        # data misfit in microseconds
        res_data = (T2_fit - target) / 1e3

        # smoothness: differences between neighboring entries (both axes)
        d_row = np.diff(C, axis=1).ravel()
        d_col = np.diff(C, axis=0).ravel()
        res_smooth = np.sqrt(w_smooth) * np.concatenate([d_row, d_col])

        # shrinkage: off-diagonal entries toward 0
        res_shrink = np.sqrt(w_shrink) * C[iu]

        return np.concatenate([res_data, res_smooth, res_shrink])

    p0 = np.zeros(len(iu[0]))        # start uncorrelated
    sol = least_squares(residuals, p0, method="trf", max_nfev=4000)

    C = _tri_to_matrix(sol.x, n)
    x_fit, T2_fit = predicted_T2sh(x, T2, alpha, C)
    T2_target = f_meas(x_fit)

    with open(cache, "wb") as f:
        pickle.dump({"C": C, "x": x, "x_fit": x_fit,
                     "T2_fit": T2_fit, "T2_target": T2_target}, f)
    return C, x, x_fit, T2_fit, T2_target


# ---------------------------------------------------------------------------
# figure  (repo house style: dashed grid, capsize errorbars, tab colors,
#          panel labels (a)-(d), frameon=False legends)
# ---------------------------------------------------------------------------

fig, axes = plt.subplots(2, 2, figsize=(8.5, 6.5),
                         gridspec_kw={"height_ratios": [1.5, 2]})

field_cfg = {
    "high": {"col": 0, "cmap": cm.Reds, "color": "tab:red", "label": "High field"},
    "low": {"col": 1, "cmap": cm.Blues, "color": "tab:blue", "label": "Low field"},
}
norm = LogNorm(vmin=min(lambda_cs), vmax=max(lambda_cs))
panel_labels = [["(a)", "(b)"], ["(c)", "(d)"]]

for field, cfg in field_cfg.items():
    col = cfg["col"]
    cmap = cfg["cmap"]
    ax_t2 = axes[0, col]
    ax_m = axes[1, col]

    x, T2, alpha = load_two_point(field)

    # fixed-lambda_c family for context (thicker so gradient is visible)
    for lam in lambda_cs:
        x_est, T2_est = predicted_T2sh(x, T2, alpha, exp_corr_matrix(x, lam))
        ax_t2.plot(x_est, T2_est / 1e3, "-", color=cmap(0.30 + 0.7 * norm(lam)),
                   lw=1.2, alpha=0.7, zorder=1)

    # inferred non-stationary matrix + its prediction
    C, xpos, x_fit, T2_fit, T2_target = fit_correlation_matrix(field)
    ax_t2.plot(x_fit, T2_fit / 1e3, ":", color=cfg["color"], lw=2, zorder=3,
               label=r"Model ($r_{nm}$)")

    # measured Ramsey shuttling data
    dx_e, T2_e, T2_e_err = load_experimental(field)
    ax_t2.errorbar(dx_e, T2_e / 1e3, yerr=T2_e_err / 1e3, fmt="o", capsize=3,
                   color=cfg["color"], zorder=4, label="Ramsey")

    ax_t2.set_ylabel(r"$T_{2}^{*,sh}$ ($\mu$s)")
    ax_t2.set_xlabel("Shuttling distance $d$ (nm)")
    ax_t2.grid(True, linestyle="--", linewidth=0.5, alpha=0.5)
    ax_t2.legend(frameon=False, fontsize=10, loc="best", ncol=1)
    ax_t2.text(-0.03, 1.1, panel_labels[0][col], transform=ax_t2.transAxes,
               fontsize=14, va="top", ha="right")
    ax_t2.set_xlim(0, 230)
    ax_t2.set_xticks([0, 50, 100, 150, 200])

    sm = cm.ScalarMappable(norm=norm, cmap=cmap)
    sm.set_array([])
    cb = fig.colorbar(sm, ax=ax_t2, pad=0.02)
    cb.set_label(r"$\lambda_c$ (nm)")

    # ---- inferred correlation matrix heatmap ----
    im = ax_m.imshow(C, cmap="RdBu_r", vmin=-1, vmax=1, origin="lower")
    ax_m.set_title(r"Inferred $r(x_n, x_m)$", fontsize=10, loc="center")
    ticks = np.arange(len(xpos))
    step = max(1, len(xpos) // 6)
    ax_m.set_xticks(ticks[::step])
    ax_m.set_xticklabels([f"{xpos[i]:.0f}" for i in ticks[::step]], fontsize=8)
    ax_m.set_yticks(ticks[::step])
    ax_m.set_yticklabels([f"{xpos[i]:.0f}" for i in ticks[::step]], fontsize=8)
    ax_m.set_xlabel(r"$x_m$ (nm)")
    ax_m.set_ylabel(r"$x_n$ (nm)")
    ax_m.text(-0.03, 1.1, panel_labels[1][col], transform=ax_m.transAxes,
              fontsize=14, va="top", ha="right")
    cb2 = fig.colorbar(im, ax=ax_m, pad=0.02)
    cb2.set_label(r"$r$")

plt.tight_layout()
out = figures_path / "fig11.pdf"
plt.savefig(out, dpi=300, bbox_inches="tight")
print(f"Saved {out}")
