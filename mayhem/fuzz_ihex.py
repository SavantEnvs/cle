#!/usr/bin/python3
"""Atheris target ihex: cle.Loader forced to the hex backend."""
import fuzzlib

if __name__ == "__main__":
    fuzzlib.run('hex', arch='ARMEL')
