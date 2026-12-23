#!/bin/sh
# Install a Sherlock Blood release binary.
# Usage: curl -fsSL https://raw.githubusercontent.com/irazasyed/sherlock-blood/main/install.sh | sh
set -eu

repo="irazasyed/sherlock-blood"
install_dir="${INSTALL_DIR:-$HOME/.local/bin}"

case "$(uname -sm)" in
  "Darwin arm64") target="macos-arm64" ;;
  "Linux x86_64") target="linux-x86_64" ;;
  "Linux aarch64"|"Linux arm64") target="linux-arm64" ;;
  *) echo "No prebuilt Sherlock Blood binary for $(uname -sm). Build from source with Blood." >&2; exit 1 ;;
esac

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
base="https://github.com/$repo/releases/latest/download"
archive="sherlock-blood-$target.tar.gz"

echo "Downloading $archive..."
curl -fsSL "$base/$archive" -o "$tmp/$archive"
curl -fsSL "$base/SHA256SUMS.txt" -o "$tmp/SHA256SUMS.txt" || true

if [ -s "$tmp/SHA256SUMS.txt" ] && grep -q " $archive\$" "$tmp/SHA256SUMS.txt"; then
  (cd "$tmp" && if command -v sha256sum >/dev/null 2>&1; then
    grep " $archive\$" SHA256SUMS.txt | sha256sum -c -
  else
    grep " $archive\$" SHA256SUMS.txt | shasum -a 256 -c -
  fi)
fi

mkdir -p "$install_dir" "$tmp/extract"
tar -xzf "$tmp/$archive" -C "$tmp/extract"
if [ ! -x "$tmp/extract/sherlock" ]; then
  echo "Archive did not contain the sherlock binary" >&2
  exit 1
fi
cp "$tmp/extract/sherlock" "$install_dir/sherlock"
chmod +x "$install_dir/sherlock"
echo "Installed $install_dir/sherlock"
echo "Ensure $install_dir is on your PATH."
