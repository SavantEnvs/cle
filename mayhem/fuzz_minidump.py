#!/usr/bin/python3
"""Atheris target minidump: cle.Loader forced to the minidump backend."""
import fuzzlib

if __name__ == "__main__":
    fuzzlib.run('minidump')
