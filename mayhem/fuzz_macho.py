#!/usr/bin/python3
"""Atheris target macho: cle.Loader forced to the mach-o backend."""
import fuzzlib

if __name__ == "__main__":
    fuzzlib.run('mach-o')
