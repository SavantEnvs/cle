#!/usr/bin/env bash
#
# mayhem/build.sh — build the ELF launcher shims for cle's Atheris harnesses and for the test oracle.
# cle is pure Python: it is imported straight from /mayhem (PYTHONPATH, set by the launcher), so there is
# nothing to compile but the shims. The Python dependencies (atheris, archinfo, pyvex, ...) are installed
# by the Dockerfile (needs network + root); this script never installs, so it is idempotent and
# air-gapped on the PATCH-tier re-run.
set -euo pipefail
[ -n "${SOURCE_DATE_EPOCH:-}" ] || unset SOURCE_DATE_EPOCH

SRC="${SRC:-/mayhem}"
cd "$SRC"
: "${CC:=clang}"
: "${DEBUG_FLAGS:=-g -gdwarf-3}"
echo "SANITIZER_FLAGS=${SANITIZER_FLAGS:-<unset>} (pure-Python project; the exec shims are not instrumented)"

build_launcher() {
  local out="$1" script="$2"
  "$CC" $DEBUG_FLAGS -O1 -DPY_SCRIPT="\"$script\"" -o "$SRC/$out" mayhem/launcher.c
}

# target name : harness script
for pair in loader-fuzz:fuzz_loader fuzz-elf:fuzz_elf fuzz-pe:fuzz_pe fuzz-macho:fuzz_macho \
            fuzz-universal2:fuzz_universal2 fuzz-cgc:fuzz_cgc fuzz-elfcore:fuzz_elfcore \
            fuzz-minidump:fuzz_minidump fuzz-ihex:fuzz_ihex fuzz-srec:fuzz_srec fuzz-te:fuzz_te \
            fuzz-xbe:fuzz_xbe fuzz-coff:fuzz_coff fuzz-uefi:fuzz_uefi fuzz-ar:fuzz_ar fuzz-cart:fuzz_cart; do
  build_launcher "${pair%%:*}" "$SRC/mayhem/${pair##*:}.py"
done
# Test oracle runner (driven by mayhem/test.sh through this ELF so the sabotage check can neuter it).
build_launcher cle-tests "$SRC/mayhem/run_tests.py"
ls "$SRC"/loader-fuzz "$SRC"/cle-tests
