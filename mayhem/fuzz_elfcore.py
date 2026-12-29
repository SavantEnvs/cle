#!/usr/bin/python3
"""Atheris target elfcore: cle.Loader forced to the elfcore backend."""
import fuzzlib

if __name__ == "__main__":
    fuzzlib.run('elfcore')
