# Figure generation (Stage 2)

Every manuscript figure is produced here. The code reads `../processed_data/` and writes `../figures/figNN.pdf`, numbered as in the manuscript.

Run everything from the repository root:

```bash
python code/make_figures.py
```

To make a single figure, run the matching script or notebook section from this directory:

| File | Figures |
|---|---|
| `main_text_figures.ipynb` | 2, 3, 4 (panels b and d: `fig04_b.pdf`, `fig04_d.pdf`), 5 (`fig05a.pdf`, `fig05b.pdf`), 6, 9 |
| `appendices_figures.ipynb` | 7, 12–26 (except the ones below) |
| `fig08_peak_shift.py` | 8 |
| `fig10_voltage_r_correlation.py` | 10 |
| `fig11_T2sh_correlation_matrix.py` | 11 |

`assets/` holds the static schematic insets that some plots read (they are not generated). Fig. 1 is an illustration, and the panels of Fig. 4 are combined with hand-drawn schematics in a vector editor.

The notebook cells for each figure can be run on their own, after the setup and data-loading cells at the top.
