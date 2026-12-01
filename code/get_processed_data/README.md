# Data processing (Stage 1)

These notebooks turn the raw HDF5 measurements (downloaded into `../data/` with `python code/download_data.py`) and the appendix simulations into the files in `../processed_data/`. They do not make the manuscript figures. That is done in `../get_plots/`.

Run all of them, and then the plots, from the repository root:

```bash
python code/make_figures.py --process
```

| Notebook | Input | Output in `processed_data/` | Used for manuscript figures |
|---|---|---|---|
| `fig23_process_stationary.ipynb` | raw data | `fig2_3/`, `fig18/`, `fig19_20/` | 2, 9, 10, 11, 22, 23, 24 |
| `fig4_process_shuttling.ipynb` | raw data | `fig4/`, `fig21_22/` | 3, 11, 22, 25, 26 |
| `fig5b_process_LZSM.ipynb` | raw data | `fig5/fig5b_floquet_spectrum.*`, `fig5/fig5b_chevron.*` | 4 |
| `fig5c_process_Rabi.ipynb` | raw data | `fig5/fig5c_driven_coherence.*`, `fig5/fig5_driven.pkl`, `fig5/fig5c_rabi_raw_traces.pkl` | 5, 6, 21 |
| `appendix_B_two_point_DC.ipynb` | simulation | `fig7/` | 7 |
| `appendix_D_coarse_model.ipynb` | simulation | `fig11_12/` | 15, 16 |
| `appendix_G_LZSM.ipynb` | simulation | `fig16/` | 20 |

The folder names in `processed_data/` keep the figure numbers of an earlier draft. The table above maps them to the manuscript numbering.

Raw files are read with the vendored `../common_scripts/core_tools/` through `../common_scripts/raw_data_loader.py`. Its dependencies are listed in the Stage 1 section of `requirements.txt`. The simulations use fixed random seeds (`appendix_B`: 42, `appendix_D`: 123, `appendix_G`: base seed `SEED = 2026` with one seed per trajectory), so reruns are reproducible.
