"""Shared Atheris driver for the cle fuzz targets (one thin mayhem/fuzz_*.py per target calls run())."""

import importlib
import logging
import sys
from io import BytesIO

import atheris

# cle reports malformed input through logging; keep it quiet (constant, input-independent setting).
logging.disable(logging.CRITICAL)

# The parser library behind each backend, instrumented along with cle itself. Instrumenting is slow in
# Python (cle alone ~2 s, cle + elftools + archinfo + pyvex + the stdlib it pulls in ~12 s), and Mayhem's
# libFuzzer sanity check gives up on a target that takes longer than its `timeout` to start, so only the
# code under test is instrumented.
PARSER_LIB = {
    "pe": "pefile",
    "minidump": "minidump",
    "uefi": "uefi_firmware",
    "AR": "arpy",
    "cart": "cart",
    "xbe": "xbe",
}


def run(backend=None, **opts):
    """Fuzz cle.Loader over a file-like object holding the input.

    backend=None is autodetection, exactly what a caller gets from cle.Loader(stream). With a backend name
    the loader is forced to that backend, but only for inputs the backend itself claims through its
    `is_compatible(stream)` classmethod: that is the contract by which Loader dispatches to a backend
    (cle/loader.py `_static_backend`), so a forced load never sees a file the Loader would not hand it.
    """
    include = ["cle"] + ([PARSER_LIB[backend]] if backend in PARSER_LIB else [])
    with atheris.instrument_imports(include=include):
        cle = importlib.import_module("cle")
    # Imported only now: pefile/minidump/... must first be loaded inside the instrumented block above.
    # ELF and PE parser libraries raise their own errors for bad headers.
    elf_error = importlib.import_module("elftools.common.exceptions").ELFError
    pe_error = importlib.import_module("pefile").PEFormatError
    rejected = (cle.CLEError, elf_error, pe_error)
    main_opts = dict(opts)
    cls = None
    if backend is not None:
        main_opts["backend"] = backend
        cls = cle.backends.ALL_BACKENDS[backend]

    def test_one_input(data):
        if cls is not None and not cls.is_compatible(BytesIO(data)):
            return
        try:
            cle.Loader(BytesIO(data), main_opts=main_opts, auto_load_libs=False)
        except rejected:
            pass

    atheris.Setup(sys.argv, test_one_input, enable_python_coverage=True)
    atheris.Fuzz()
