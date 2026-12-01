# Shuttling-dressed-spin

Data analysis and figure code for

> **Coherence Protection for Mobile Spin Qubits in Silicon**<br>
> J. A. Krzywda, Y. Matsumoto, M. De Smet, L. Tryputen, S. L. de Snoo, S. V. Amitonov, E. van Nieuwenburg, G. Scappucci, L. M. K. Vandersypen<br>
> [arXiv:2602.09179](https://arxiv.org/abs/2602.09179) (2026)

[![arXiv](https://img.shields.io/badge/arXiv-2602.09179-b31b1b.svg)](https://arxiv.org/abs/2602.09179)
[![Data](https://img.shields.io/badge/Data-Zenodo%2018470200-1682d1.svg)](https://doi.org/10.5281/zenodo.18470200)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

The paper shows how to protect the coherence of an electron spin qubit while it is shuttled back and forth in a $^{28}$Si/SiGe quantum-dot device. It combines micromagnet design, motional narrowing, and dressed-state driving to extend the coherence time of the moving qubit by nearly an order of magnitude, to more than 30 µs. This repository contains everything needed to reproduce the data figures of the paper, starting either from the processed data included here or from the raw measurements on Zenodo.

---

## 1. Install

Tested with Python 3.12 on macOS.

```bash
git clone https://github.com/jan-a-krzywda/Shuttling-dressed-spin.git
cd Shuttling-dressed-spin

python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Recreate the figures (about 5 minutes)

The processed data is included in the repository, so no download is needed:

```bash
python code/make_figures.py
```

This writes every data figure to `code/figures/figNN.pdf`, numbered as in the paper (see the [figure index](#figure-index)). The notebooks run in memory, so the `.ipynb` files on disk are not modified. You can also open the notebooks in `code/get_plots/` and run them cell by cell.

## 3. Recreate everything from the raw data

**Step 1: download the raw measurements.** This fetches about 1.2 GB from [Zenodo (10.5281/zenodo.18470200)](https://doi.org/10.5281/zenodo.18470200):

```bash
python code/download_data.py
```

The script downloads `raw_data.zip`, checks its MD5 checksum, and extracts the `ds_<uuid>.hdf5` files into `code/data/`. If the download is interrupted, run the command again and it resumes. To download by hand instead, get `raw_data.zip` from the Zenodo page and put the `ds_*.hdf5` files directly in `code/data/`.

**Step 2: process the data and make the figures.**

```bash
python code/make_figures.py --process
```

This reruns every notebook in `code/get_processed_data/` and then the plotting step. The notebooks fit the measurements and run the numerical simulations of the appendices, and their output overwrites `code/processed_data/`.

| Step | Run time | Peak memory |
|---|---|---|
| Fits of the measurements (4 notebooks) | about 10 min | < 1 GB |
| `appendix_B_two_point_DC.ipynb` (Fig. 7) | < 1 min | < 1 GB |
| `appendix_D_coarse_model.ipynb` (Figs. 15, 16) | about 20 min | 1.5 GB |
| `appendix_G_LZSM.ipynb` (Fig. 20) | about 1 h 45 min | 3 GB |

These times were measured on an 8-core laptop. `make_figures.py` runs the notebooks one at a time. Avoid running the two long simulations in parallel on a machine with little memory.

### Reproducibility

- **Fits:** reprocessing the raw data reproduces the stored processed data to within 10⁻⁵.
- **Simulations:** they use fixed random seeds, so reruns give identical output. The seeds are 42 in `appendix_B`, 123 in `appendix_D`, and a base seed `SEED = 2026` in `appendix_G`, from which every trajectory gets its own seed.
- **Simulated figures differ from the published ones in detail.** The simulations behind Figs. 7, 15, 16 and 20 were run for the paper without recorded seeds. The data in this repository comes from seeded reruns with the same parameters and sample sizes (100 samples for Fig. 7, 100 configurations for Figs. 15 and 16, 200 trajectories per point for Fig. 20). These figures therefore match the published ones statistically, but the positions of individual points and the residual noise patterns differ.
- **Software:** the figures in the paper were made with Matplotlib 3.10.7, which `requirements.txt` pins. Other versions run fine, but tick placement and figure margins can differ slightly.

---

## Figure index

| Paper figure | Output in `code/figures/` | Made by (`code/get_plots/`) | Processed data (`code/processed_data/`) |
|---|---|---|---|
| Fig. 1: device and protocol | — | schematic, not generated | — |
| Fig. 2: stationary coherence | `fig02.pdf` | `main_text_figures.ipynb` | `fig2_3/` |
| Fig. 3: shuttling coherence | `fig03.pdf` | `main_text_figures.ipynb` | `fig4/` |
| Fig. 4: dressed-state shuttling, panels (b), (d) | `fig04_b.pdf`, `fig04_d.pdf` | `main_text_figures.ipynb` | `fig5/fig5b_*` |
| Fig. 5: driven coherence | `fig05a.pdf`, `fig05b.pdf` | `main_text_figures.ipynb` | `fig5/` |
| Fig. 6: overview | `fig06.pdf` | `main_text_figures.ipynb` | `fig2_3/`, `fig4/`, `fig5/` |
| Fig. 7: DC approximation | `fig07.pdf` | `appendices_figures.ipynb` | `fig7/` |
| Fig. 8: peak shift | `fig08.pdf` | `fig08_peak_shift.py` | — (analytic) |
| Fig. 9: two-point correlation | `fig09.pdf` | `main_text_figures.ipynb` | `fig2_3/` |
| Fig. 10: correlation vs gate voltage | `fig10.pdf` | `fig10_voltage_r_correlation.py` | `fig18/` |
| Fig. 11: inferred correlation matrix | `fig11.pdf` | `fig11_T2sh_correlation_matrix.py` | `fig2_3/`, `fig4/` |
| Figs. 12–14: model illustrations | `fig12.pdf`–`fig14.pdf` | `appendices_figures.ipynb` | — (computed in the notebook) |
| Figs. 15, 16: coarse-grained model benchmark | `fig15.pdf`, `fig16.pdf` | `appendices_figures.ipynb` | `fig11_12/` |
| Figs. 17–19: filter function, LZSM picture | `fig17.pdf`–`fig19.pdf` | `appendices_figures.ipynb` | — (computed in the notebook) |
| Fig. 20: LZSM, RWA vs effective model | `fig20.pdf` | `appendices_figures.ipynb` | `fig16/` |
| Fig. 21: raw Rabi traces | `fig21.pdf` | `appendices_figures.ipynb` | `fig5/fig5c_rabi_raw_traces.pkl` |
| Fig. 22: trade-off | `fig22.pdf` | `appendices_figures.ipynb` | `fig2_3/`, `fig4/` |
| Figs. 23, 24: two-point data, high and low field | `fig23.pdf`, `fig24.pdf` | `appendices_figures.ipynb` | `fig19_20/` |
| Figs. 25, 26: shuttling data, high and low field | `fig25.pdf`, `fig26.pdf` | `appendices_figures.ipynb` | `fig21_22/` |

Notes:
- **Fig. 4** combines the data panels (b) and (d) from the code with hand-drawn schematic panels (a) and (c), which were put together in a vector editor.
- **Folder names** in `code/processed_data/` follow the figure numbers of an earlier draft. Use the table above to find the data for each figure.
- **[`code/get_processed_data/README.md`](code/get_processed_data/README.md)** lists which notebook writes each folder.

---

## Repository structure

```text
Shuttling-dressed-spin/
├── requirements.txt
└── code/
    ├── download_data.py      # fetch the raw HDF5 data from Zenodo into data/
    ├── make_figures.py       # rebuild all figures (--process: also redo the analysis)
    ├── data/                 # raw HDF5 files (downloaded, not in git)
    ├── processed_data/       # results of the analysis and simulations (in git)
    ├── figures/              # generated figNN.pdf (not in git)
    ├── get_processed_data/   # step 1: raw data and simulations -> processed_data/
    ├── get_plots/            # step 2: processed_data/ -> figures/
    │   └── assets/           # schematic insets used in some plots
    └── common_scripts/       # shared loading, fitting and simulation code
        └── core_tools/       # minimal HDF5 reader from core_tools (BSD-2-Clause, see its LICENSE)
```

## Citation

If you use this code or data, please cite:

```bibtex
@article{Krzywda2026CoherenceProtection,
  title         = {Coherence Protection for Mobile Spin Qubits in Silicon},
  author        = {Krzywda, Jan A. and Matsumoto, Yuta and De Smet, Maxim and Tryputen, Larysa and de Snoo, Sander L. and Amitonov, Sergey V. and van Nieuwenburg, Evert and Scappucci, Giordano and Vandersypen, Lieven M. K.},
  journal       = {arXiv preprint arXiv:2602.09179},
  year          = {2026},
  eprint        = {2602.09179},
  archivePrefix = {arXiv},
  primaryClass  = {cond-mat.mes-hall},
  url           = {https://arxiv.org/abs/2602.09179}
}
```

## License

- **Code:** MIT, see [LICENSE](LICENSE).
- **Raw data:** on Zenodo under CC-BY-4.0.
- **Bundled `core_tools` reader:** BSD-2-Clause, see [code/common_scripts/core_tools/LICENSE](code/common_scripts/core_tools/LICENSE).

## Authors

QuTech and Kavli Institute of Nanoscience, Delft University of Technology, and Applied Quantum Algorithms, Leiden University. For questions about the code, please open an issue.
