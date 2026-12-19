#!/bin/sh
set -eu
sh extend.sh
uv pip install --only-binary=:all: --python python3.12 --target .deps/packaging-20.9 setuptools==75.8.0
ln -sfn setuptools/_distutils .deps/packaging-20.9/distutils
for d in .deps/packaging-20.9/setuptools/_vendor/*; do
  [ -d "$d" ] || continue
  name=$(basename "$d")
  case "$name" in jaraco|more_itertools|backports|importlib_resources|platformdirs) ln -sfn "setuptools/_vendor/$name" ".deps/packaging-20.9/$name";; esac
done
