#!/usr/bin/python3
"""Known-answer oracle for cle: load committed fixtures and assert exact parsed values.

Run through the /mayhem/cle-tests ELF launcher (not directly), so the verify-repo sabotage check can
neuter it. Prints `RUNTESTS tests=<n> passed=<p> failed=<f> skipped=0`; exit 0 iff failed == 0.
The expected values were cross-checked with readelf (ELF) and are fixed properties of the fixtures
built from a tiny C file with `counter = 7`, `add()`, `main()`, `_start()`.
"""

import logging
import os
import sys
from io import BytesIO

import cle
import elftools.common.exceptions

logging.disable(logging.CRITICAL)
HERE = os.path.dirname(os.path.abspath(__file__))
passed = failed = 0


def check(name, cond):
    global passed, failed
    if cond:
        passed += 1
        print(f"PASS {name}")
    else:
        failed += 1
        print(f"FAIL {name}")


def load(rel, **opts):
    return cle.Loader(os.path.join(HERE, rel), auto_load_libs=False, main_opts=opts)


def main():
    # ELF x86-64: arch, entry, extents, symbols, segment contents.
    ld = load("fuzz-elf/testsuite/seed.elf")
    o = ld.main_object
    check("elf backend", type(o).__name__ == "ELF")
    check("elf arch", o.arch.name == "AMD64")
    check("elf entry", o.entry == 0x401020)
    check("elf extents", (o.min_addr, o.max_addr) == (0x400000, 0x403003))
    check("elf add symbol", ld.find_symbol("add").rebased_addr == 0x401000 and ld.find_symbol("add").size == 10)
    check("elf main symbol", ld.find_symbol("main").rebased_addr == 0x401010)
    check("elf counter symbol", ld.find_symbol("counter").rebased_addr == 0x403000)
    check("elf counter value", ld.memory.unpack_word(0x403000, size=4) == 7)
    check("elf segments", [(s.vaddr, s.memsize) for s in o.segments][-1] == (0x403000, 4))

    # PE, Mach-O, CGC, COFF object, ar archive: backend class, arch and entry.
    for rel, cls, arch, entry in (
        ("fuzz-pe/testsuite/seed.exe", "PE", "AMD64", 0x140001020),
        ("fuzz-macho/testsuite/seed.macho", "MachO", "AMD64", 0x1000003E0),
        ("fuzz-cgc/testsuite/seed.cgc", "CGC", "X86", 0x8049040),
    ):
        o = load(rel).main_object
        check(f"{cls} backend", type(o).__name__ == cls)
        check(f"{cls} arch", o.arch.name == arch)
        check(f"{cls} entry", o.entry == entry)
    check("coff backend", type(load("fuzz-coff/testsuite/seed.obj").main_object).__name__ == "Coff")
    check("ar backend", type(load("fuzz-ar/testsuite/seed.ar").main_object).__name__ == "StaticArchive")

    # Intel HEX (the spec's example record): exact bytes at 0x100.
    ld = load("fuzz-ihex/testsuite/seed.hex", backend="hex", arch="ARMEL")
    check("ihex bytes", ld.memory.load(0x100, 4) == bytes([0x21, 0x46, 0x01, 0x36]))
    # Motorola S-record: S1 data record at address 0.
    ld = load("fuzz-srec/testsuite/seed.srec", backend="srec", arch="ARMEL")
    check("srec bytes", ld.memory.load(0, 4) == bytes([0x28, 0x5F, 0x24, 0x5F]))

    # Blob backend with an explicit base and entry.
    ld = cle.Loader(
        BytesIO(b"ABCDEFGH"),
        main_opts={"backend": "blob", "arch": "AMD64", "base_addr": 0x1000, "entry_point": 0x1004},
        auto_load_libs=False,
    )
    check("blob bytes", ld.memory.load(0x1002, 3) == b"CDE")
    check("blob entry", ld.main_object.entry == 0x1004)

    # Garbage forced through the ELF backend is rejected with a declared parse error.
    try:
        cle.Loader(BytesIO(b"not an elf at all" * 4), main_opts={"backend": "elf"}, auto_load_libs=False)
        check("garbage rejected", False)
    except (cle.CLEError, elftools.common.exceptions.ELFError):
        check("garbage rejected", True)

    print(f"RUNTESTS tests={passed + failed} passed={passed} failed={failed} skipped=0")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # setup failure is a hard failure, never a vacuous pass
        import traceback

        traceback.print_exc()
        print("RUNTESTS tests=1 passed=0 failed=1 skipped=0")
        sys.exit(1)
