"""
Raw Experimental Data Loader

This module provides functions to load raw experimental data from UUIDs.
Data is typically stored in HDF5 format and accessed through core_tools.
"""

import sys
from pathlib import Path
from typing import Union, List, Optional

DEFAULT_DATA_PATH = Path(__file__).resolve().parent.parent / "data"   # code/data/


def _import_core_tools():
    """Import the HDF5 reader from the minimal core_tools bundled in common_scripts/."""
    common = str(Path(__file__).resolve().parent)
    if common not in sys.path:
        sys.path.insert(0, common)
    from core_tools.data.ds.ds_hdf5 import load_hdf5_uuid
    return load_hdf5_uuid


def load_raw_data_by_uuid(
    uuid: Union[int, List[int], str],
    data_path: Optional[Union[str, Path]] = None,
    field: Optional[str] = None,
    experiment_type: Optional[str] = None
):
    """
    Load raw experimental data by UUID.
    
    Parameters:
    -----------
    uuid : int, str, or list
        UUID(s) of the experiment(s). Can be string with underscores (will be cleaned)
    data_path : str or Path, optional
        Path where HDF5 files are stored/cached. If None, uses default data/ directory
    field : str, optional
        'high' or 'low' field (for metadata/annotation purposes)
    experiment_type : str, optional
        'Ramsey', 'Echo', 'CPMG-3', etc. (for metadata/annotation purposes)
    
    Returns:
    --------
    dataset or list of datasets
        Single dataset if uuid is scalar, list of datasets if uuid is a list.
        Failed loads return None in the list.
    """
    load_hdf5_uuid = _import_core_tools()
    
    data_path = DEFAULT_DATA_PATH if data_path is None else Path(data_path)
    data_path_str = str(data_path)
    
    def _clean_uuid(u):
        """Clean UUID by removing underscores and converting to int."""
        if isinstance(u, str):
            u = int(u.replace('_', ''))
        return int(u)
    
    def _load_single(u):
        """Load a single UUID."""
        try:
            clean_uuid = _clean_uuid(u)
            expected_file = Path(data_path_str) / f"ds_{clean_uuid}.hdf5"
            
            # Check if file exists before trying to load
            if not expected_file.exists():
                print(f"Warning: HDF5 file not found for UUID {u}: {expected_file} "
                      "(download the raw data with `python code/download_data.py`)")
                return None
            
            ds = load_hdf5_uuid(clean_uuid, data_path_str)
            return ds
        except FileNotFoundError as e:
            print(f"Warning: File not found for UUID {u}: {e}")
            return None
        except Exception as e:
            print(f"Warning: Failed to load UUID {u}: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    if isinstance(uuid, (list, tuple)):
        datasets = []
        for u in uuid:
            datasets.append(_load_single(u))
        return datasets
    else:
        return _load_single(uuid)


def load_experiment_group(
    uuid_list: List[Union[int, str]],
    data_path: Optional[Union[str, Path]] = None,
    field: Optional[str] = None,
    experiment_type: Optional[str] = None
):
    """
    Load a group of related experiments (e.g., all Ramsey measurements at different distances).
    
    Parameters:
    -----------
    uuid_list : list of ints or strings
        List of UUIDs for related experiments
    data_path : str or Path, optional
        Path where HDF5 files are stored/cached
    field : str, optional
        'high' or 'low' field (for metadata/annotation)
    experiment_type : str, optional
        'Ramsey', 'Echo', 'CPMG-3', etc. (for metadata/annotation)
    
    Returns:
    --------
    list of datasets
        List of loaded datasets. Failed loads are None.
    """
    return load_raw_data_by_uuid(uuid_list, data_path, field, experiment_type)


def get_default_data_path() -> Path:
    """
    Get the default data path for raw experimental data.
    
    Returns:
    --------
    Path
        Default path to data directory
    """
    return DEFAULT_DATA_PATH

