#!/usr/bin/python3
"""Atheris target srec: cle.Loader forced to the srec backend."""
import fuzzlib

if __name__ == "__main__":
    fuzzlib.run('srec', arch='ARMEL')
