#!/usr/bin/python3
"""Atheris target uefi: cle.Loader forced to the uefi backend."""
import fuzzlib

if __name__ == "__main__":
    fuzzlib.run('uefi', arch='AMD64')
