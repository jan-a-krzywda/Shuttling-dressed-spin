"""Regenerate the manuscript figures.

    python code/make_figures.py                # Stage 2 only: processed_data/ -> figures/
    python code/make_figures.py --process      # Stage 1 + 2: raw data (code/data/) -> processed_data/ -> figures/

Stage 2 runs the plotting notebooks and scripts in ``code/get_plots/`` and
writes ``code/figures/figNN.pdf`` using the numbering of the submitted
manuscript (see README.md for the full list). Notebooks are executed in
memory, so the ``.ipynb`` files on disk are left untouched.
"""
import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

CODE = Path(__file__).resolve().parent

PROCESSING_NOTEBOOKS = [
    # experimental data (needs the Zenodo HDF5 files in code/data/)
    "fig23_process_stationary.ipynb",
    "fig4_process_shuttling.ipynb",
    "fig5b_process_LZSM.ipynb",
    "fig5c_process_Rabi.ipynb",
    # numerical simulations (no raw data needed; stochastic, can take a while)
    "appendix_B_two_point_DC.ipynb",
    "appendix_D_coarse_model.ipynb",
    "appendix_G_LZSM.ipynb",
]
PLOT_SCRIPTS = [
    "fig08_peak_shift.py",
    "fig10_voltage_r_correlation.py",
    "fig11_T2sh_correlation_matrix.py",
]
PLOT_NOTEBOOKS = [
    "main_text_figures.ipynb",
    "appendices_figures.ipynb",
]


def run_notebook(path: Path, kernel: str) -> bool:
    import nbformat
    from nbclient import NotebookClient

    nb = nbformat.read(path, as_version=4)
    t0 = time.time()
    client = NotebookClient(nb, timeout=None, kernel_name=kernel, allow_errors=True,
                            resources={"metadata": {"path": str(path.parent)}})
    client.execute()
    errors = [(i, o["ename"], o["evalue"]) for i, c in enumerate(nb.cells)
              for o in c.get("outputs", []) if o.get("output_type") == "error"]
    status = "ok" if not errors else f"{len(errors)} error(s)"
    print(f"  {path.name}: {status} ({time.time() - t0:.0f} s)")
    for i, name, msg in errors:
        print(f"    cell {i}: {name}: {msg[:200]}")
    return not errors


def run_script(path: Path) -> bool:
    env = dict(os.environ, MPLBACKEND="Agg")
    t0 = time.time()
    r = subprocess.run([sys.executable, path.name], cwd=path.parent, env=env,
                       capture_output=True, text=True)
    status = "ok" if r.returncode == 0 else f"failed (exit {r.returncode})"
    print(f"  {path.name}: {status} ({time.time() - t0:.0f} s)")
    if r.returncode:
        print(r.stderr[-2000:])
    return r.returncode == 0


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--process", action="store_true",
                    help="also rerun the processing notebooks (raw data -> processed_data/)")
    ap.add_argument("--kernel", default="python3",
                    help="Jupyter kernel used to execute notebooks (default: python3)")
    args = ap.parse_args()

    (CODE / "figures").mkdir(exist_ok=True)
    ok = True
    if args.process:
        print("Stage 1: processing (get_processed_data/)")
        for nb in PROCESSING_NOTEBOOKS:
            ok &= run_notebook(CODE / "get_processed_data" / nb, args.kernel)
    print("Stage 2: plotting (get_plots/)")
    for s in PLOT_SCRIPTS:
        ok &= run_script(CODE / "get_plots" / s)
    for nb in PLOT_NOTEBOOKS:
        ok &= run_notebook(CODE / "get_plots" / nb, args.kernel)

    pdfs = sorted(p.name for p in (CODE / "figures").glob("fig*.pdf"))
    print(f"\n{len(pdfs)} figure files in code/figures/: {' '.join(pdfs)}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
