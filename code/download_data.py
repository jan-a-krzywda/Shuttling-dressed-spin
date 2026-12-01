"""Download the raw measurement data from Zenodo into code/data/.

    python code/download_data.py

Downloads raw_data.zip (about 1.2 GB) from https://doi.org/10.5281/zenodo.18470200,
checks its MD5 checksum, and extracts the ds_<uuid>.hdf5 files into code/data/.
An interrupted download is resumed when the script is run again. Only needed to
rerun the processing stage (python code/make_figures.py --process); the figures
themselves can be rebuilt from the processed data included in the repository.
"""
import argparse
import hashlib
import re
import shutil
import sys
import urllib.request
import zipfile
from pathlib import Path

RECORD = "18470200"
URL = f"https://zenodo.org/records/{RECORD}/files/raw_data.zip?download=1"
MD5 = "d8338e4f5a9a85620a43251d4c0e22f6"
SIZE = 1161312547
DATA_DIR = Path(__file__).resolve().parent / "data"
HDF5 = re.compile(r"^ds_\d+\.hdf5$")


def md5sum(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(zip_path: Path) -> None:
    done = zip_path.stat().st_size if zip_path.exists() else 0
    if done >= SIZE:
        return
    req = urllib.request.Request(URL, headers={"Range": f"bytes={done}-"} if done else {})
    with urllib.request.urlopen(req) as r, open(zip_path, "ab" if done else "wb") as f:
        if done and r.status != 206:  # server ignored the range request: start over
            f.seek(0)
            f.truncate()
            done = 0
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
            done += len(chunk)
            print(f"\r  {done / 1e9:5.2f} / {SIZE / 1e9:.2f} GB", end="", flush=True)
    print()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--keep-zip", action="store_true", help="keep raw_data.zip after extraction")
    args = ap.parse_args()

    DATA_DIR.mkdir(exist_ok=True)
    zip_path = DATA_DIR / "raw_data.zip"
    print(f"Downloading {URL}")
    download(zip_path)

    print("Checking MD5 ...")
    if md5sum(zip_path) != MD5:
        zip_path.unlink()
        sys.exit("MD5 mismatch: the download was corrupted and has been deleted. Please run again.")

    n = 0
    with zipfile.ZipFile(zip_path) as z:
        for info in z.infolist():
            name = Path(info.filename).name
            if info.is_dir() or "__MACOSX" in info.filename or not HDF5.match(name):
                continue  # skip folders and macOS metadata files
            with z.open(info) as src, open(DATA_DIR / name, "wb") as dst:
                shutil.copyfileobj(src, dst)
            n += 1
    print(f"Extracted {n} HDF5 files to {DATA_DIR}")
    if not args.keep_zip:
        zip_path.unlink()


if __name__ == "__main__":
    main()
