"""Two-point correlation figure for 65mV, 75mV, and 85mV data (Fig-3 style).

Loads the voltage-comparison data produced at the end of
fig23_process_stationary.ipynb (processed_data/fig18/data.json), and plots all
three voltages side by side in the same form as Figure 3 of
main_text_figures.ipynb:
  - top row:    T2^{0n} measured vs uncorrelated limit (with fill)
  - bottom row: correlation coefficient r_{0n}

Colors match Figure 18 of appendices_figures.ipynb:
  130mV -> tab:red, 150mV -> tab:orange, 170mV -> tab:olive.
"""

import json
import sys
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import interp1d

# --- paths ------------------------------------------------------------------
code_path = Path(__file__).resolve().parent.parent
processed_data_path = code_path / 'processed_data'
figures_path = code_path / 'figures'
figures_path.mkdir(exist_ok=True)

common_path = code_path / 'common_scripts'
if str(common_path) not in sys.path:
    sys.path.insert(0, str(common_path))
import correlation_fun  # noqa: E402

# --- load voltage data ------------------------------------------------------
with open(processed_data_path / 'fig18' / 'data.json', 'r') as f:
    data_fig18 = json.load(f)
params_all_voltages = data_fig18['params_all_voltages']
# data_fig18['voltage_labels'] == ['65mV', '75mV', '85mV']

# Select all three voltages. Colors match Fig 18; display labels use actual mV.
selected = [
    {"idx": 0, "color": "tab:red",    "label": "130 mV"},
    {"idx": 1, "color": "tab:orange", "label": "150 mV"},
    {"idx": 2, "color": "tab:olive",  "label": "170 mV"},
]

# --- figure (mirrors Figure 3 layout, extended to 3 columns) ---------------
ncols = len(selected)
fig3 = plt.figure(figsize=(9, 3.2))
gs = fig3.add_gridspec(2, ncols, height_ratios=[2.2, 1], hspace=0.3, wspace=0.4)

# ax layout per column: [main_col0, r_col0, main_col1, r_col1, ...]
ax3 = []
for c in range(ncols):
    ax3.append(fig3.add_subplot(gs[0, c]))
    ax3.append(fig3.add_subplot(gs[1, c]))

for ncol, sel in enumerate(selected):
    params = params_all_voltages[sel["idx"]]
    color = sel["color"]

    chi1 = params["chi1"]
    chi12 = params["chi12"]

    # --- measured T2^{0n} and uncorrelated limit T12eff --------------------
    n12 = len(chi12)  # 8 positions
    T2_0n_measured = np.array([chi12[k]["T2"] for k in range(n12)]) / 1e3
    dT2_0n_measured = np.array([chi12[k]["dT"] for k in range(n12)]) / 1e3
    distances = np.array([chi1[k + 1]["x"] for k in range(n12)])

    # Uncorrelated limit (identity correlation matrix), same as Fig 18 / Fig 3.
    T12eff_values = []
    for k in range(n12):
        T2_xn = chi1[0]["T2"]
        T2_xm = chi1[k + 1]["T2"]
        alpha_xn = chi1[0]["n"]
        alpha_xm = chi1[k + 1]["n"]
        T12eff, _ = correlation_fun.calculate_chi_with_background_corrected(
            [T2_xn, T2_xm], [alpha_xn, alpha_xm], 2, np.eye(2), 1e99, 2
        )
        T12eff_values.append(T12eff / 1e3)
    T12eff_values = np.array(T12eff_values)

    # Filter noisy points before interpolation (same criterion as Fig 18).
    mask = dT2_0n_measured <= 0.8 * T2_0n_measured
    f_measured = interp1d(distances[mask], T2_0n_measured[mask],
                          kind='quadratic', fill_value='extrapolate')
    f_eff = interp1d(distances[mask], T12eff_values[mask],
                     kind='quadratic', fill_value='extrapolate')

    x_interp = np.linspace(np.min(distances), np.max(distances), 100)
    ymeasured_interp = f_measured(x_interp)
    yeff_interp = f_eff(x_interp)

    ax_main = ax3[ncol * 2]
    ax_r = ax3[ncol * 2 + 1]

    line_measured = ax_main.errorbar(
        distances, T2_0n_measured, yerr=dT2_0n_measured,
        fmt='s', capsize=3, ms=4, color=color, label='Measured'
    )
    line_uncorr, = ax_main.plot(
        x_interp, yeff_interp, "--", color=color, label='Uncorrelated limit'
    )
    ax_main.plot(x_interp, ymeasured_interp, "-", color=color, alpha=0.6)
    ax_main.fill_between(x_interp, yeff_interp, ymeasured_interp,
                         where=(yeff_interp > ymeasured_interp),
                         color=color, alpha=0.15)
    ax_main.fill_between(x_interp, yeff_interp, ymeasured_interp,
                         where=(yeff_interp < ymeasured_interp),
                         color=color, alpha=0.15)

    ax_main.legend([line_measured.lines[0], line_uncorr],
                   ['Measured', 'Uncorrelated limit'],
                   frameon=False, loc='upper right', fontsize=9)
    ax_main.set_ylim(0, 19)
    ax_main.set_yticks([0, 5, 10, 15])
    ax_main.set_ylabel(r"$T_{2}^{*,0n}$ ($\mu$s)")
    ax_main.grid(True, linestyle='--', alpha=0.5)
    ax_main.set_xticks([0, 50, 100, 150, 200])
    ax_main.set_xticklabels([r"$x_0$", 50, 100, 150, 200])
    ax_main.set_xlim(0, 230)

    main_labels = ['(a)', '(b)', '(c)']
    ax_main.text(-0.03, 1.05, main_labels[ncol], transform=ax_main.transAxes,
                 fontsize=14, va='top', ha='right')
    ax_main.text(0.03, 1.08, sel["label"], transform=ax_main.transAxes,
                 va='top', ha='left', color=color, fontsize=9)

    # --- correlation coefficient r_{0n} ------------------------------------
    distances_r = np.array([chi12[k]["x"] for k in range(n12)])
    r0n = np.array([chi12[k]["rnm"] for k in range(n12)])
    r0n_err = np.array([chi12[k]["rnm_err"] for k in range(n12)])

    ax_r.errorbar(distances_r, r0n, yerr=r0n_err, fmt='.', capsize=3, color=color)
    ax_r.set_ylabel(r"Correlation $r_{0n}$", color=color)
    ax_r.set_ylim(-1, 1)
    ax_r.set_yticks([-1, 0, 1])
    ax_r.set_xlim(0, 230)
    ax_r.set_xticks([0, 50, 100, 150, 200])
    ax_r.set_xticklabels([r"$x_0$", 50, 100, 150, 200])
    ax_r.yaxis.label.set_color(color)
    ax_r.grid(True, linestyle='--', alpha=0.5)
    ax_r.set_xlabel("Position $x_n$ (nm)")

fig3.align_ylabels(ax3)
plt.tight_layout()
plt.subplots_adjust(top = 0.95, bottom = 0.17, left = 0.08, right = 0.98)
out = figures_path / "fig10.pdf"
plt.savefig(out, dpi=300)
print(f"Saved {out}")
plt.show()
