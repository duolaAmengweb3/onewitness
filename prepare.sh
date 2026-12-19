#!/bin/sh
set -eu
for spec in click:8.1.8:8.2.0:8.2.1:8.3.0 rich:13.7.1:13.8.0:13.8.1:13.9.4 packaging:21.2:21.3:22.0:23.0; do
  name=${spec%%:*}
  for version in $(echo "${spec#*:}" | tr ':' ' '); do
    dest=".deps/$name-$version"
    [ -f "$dest/.ok" ] && continue
    extra=''
    case "$name" in
      rich) extra='pygments==2.18.0 markdown-it-py==3.0.0 mdurl==0.1.2' ;;
      packaging) extra='pyparsing==2.4.7' ;;
    esac
    uv pip install --only-binary=:all: --python python3.12 --target "$dest" "$name==$version" $extra
    touch "$dest/.ok"
  done
done
