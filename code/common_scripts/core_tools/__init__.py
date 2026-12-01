# Minimal vendored subset of QuTech's core_tools (https://github.com/stephanlphilips/core_tools):
# only the modules needed to read the HDF5 measurement files with
# core_tools.data.ds.ds_hdf5.load_hdf5_uuid. The SQL modules are imported by
# that reader but no database connection is made.
__version__ = "1.5.12"
