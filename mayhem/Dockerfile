# syntax=docker/dockerfile:1.7
#
# Commit image for cle (pure Python), on the org base. The Python dependencies (atheris and cle's
# runtime deps) go into the base's system Python as root with network access; build.sh only compiles
# the ELF launcher shims, so its offline re-run stays air-gapped. cle itself is NOT installed: the
# launchers set PYTHONPATH=/mayhem so a patched source tree is what runs.
#
# archinfo/pyvex: upstream pins 10.0.11.dev0, which is not on PyPI; the newest release (10.0.10) is used.
FROM ghcr.io/savantenvs/base:20261023

ARG COMMIT
ARG REPO_URL
ARG SOURCE_DATE_EPOCH
ARG SANITIZER_FLAGS

USER root
RUN pip3 install --no-cache-dir --break-system-packages \
      atheris==3.1.0 archinfo==10.0.10 pyvex==10.0.10 "arpy>=1.1.1,<=2.4.0" cart "minidump>=0.0.10" \
      pefile==2024.8.26 "pyelftools>=0.29" "pyxbe~=1.0.3" "pyxdia~=0.1" sortedcontainers "uefi-firmware~=1.16"

USER mayhem
WORKDIR /mayhem
COPY --chown=2000:2000 . /mayhem

RUN bash mayhem/build.sh
RUN if [ -f mayhem/test.sh ]; then bash mayhem/test.sh; else echo "no mayhem/test.sh"; fi

LABEL org.opencontainers.image.source="${REPO_URL}" \
      org.opencontainers.image.revision="${COMMIT}" \
      rlenv.tier="commit" \
      rlenv.source_date_epoch="${SOURCE_DATE_EPOCH}" \
      rlenv.user="mayhem"

USER mayhem
WORKDIR /mayhem
