#!/usr/bin/env bash
set -euo pipefail

if [[ $# != 1 || "$(uname -sm)" != "Linux x86_64" ]]; then
    echo 'Usage on Linux x86_64: install-lean.sh INSTALL_DIRECTORY' >&2
    exit 2
fi

dest=$1
version=4.19.0
archive=lean-${version}-linux.tar.zst
sha=6fe3ce97a58f44e2b3567d455b994eacec5bfe9ae7774f2a573444480ba813fe
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
curl -fsSL --retry 3 "https://github.com/leanprover/lean4/releases/download/v${version}/${archive}" -o "$tmp/$archive"
(cd "$tmp" && echo "$sha  $archive" | sha256sum --check --status)
mkdir -p "$dest"
tar --zstd -xf "$tmp/$archive" -C "$dest"
"$dest/lean-${version}-linux/bin/lean" --version
