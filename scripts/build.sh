#!/bin/bash
# build.sh: downloads Firefox's source, applies Lodestar's changes and builds one version.
# Usage: scripts/build.sh <x86_64|arm64> <work folder>
# The work folder needs about 40 GB free, and its path must not contain spaces.
set -euo pipefail # Stop at the first error, unset name or failed pipe.

ARCH=${1:?choose x86_64 or arm64} # Which kind of Mac to build for.
WORK=${2:?give a work folder} # Where the source and build output go.
LODESTAR_ROOT=$(cd "$(dirname "$0")/.." && pwd) # Top folder of this project.
export LODESTAR_ROOT # Let the mozconfig files find the shared settings.
VERSION=$(sed -n 's/^FIREFOX=//p' "$LODESTAR_ROOT/VERSION") # Firefox version to build from.
BASE=https://archive.mozilla.org/pub/firefox/releases/$VERSION # Mozilla's official download folder.
SOURCE=$WORK/src/firefox-${VERSION%esr} # Folder name inside Mozilla's archive.

[[ $WORK != *" "* ]] || { echo "error: the work folder path contains a space" >&2; exit 1; } # Mozilla's build fails on spaces.
[[ $ARCH == x86_64 || $ARCH == arm64 ]] || { echo "error: unknown Mac type $ARCH" >&2; exit 1; } # Catch typing mistakes.

if [[ ! -d $SOURCE ]]; then # Download only the first time.
  mkdir -p "$WORK/download" "$WORK/src" # Create the folders.
  curl -fsSL -o "$WORK/download/SHA256SUMS" "$BASE/SHA256SUMS" # Get Mozilla's checksums.
  curl -fL -C - -o "$WORK/download/source.tar.xz" "$BASE/source/firefox-$VERSION.source.tar.xz" # Get the source, resuming if interrupted.
  WANT=$(awk -v f="source/firefox-$VERSION.source.tar.xz" '$2 == f {print $1}' "$WORK/download/SHA256SUMS") # Expected checksum.
  GOT=$(shasum -a 256 "$WORK/download/source.tar.xz" | cut -d' ' -f1) # Actual checksum.
  [[ -n $WANT && $WANT == "$GOT" ]] || { echo "error: the download does not match Mozilla's checksum" >&2; exit 1; } # Refuse a damaged or altered file.
  tar -xf "$WORK/download/source.tar.xz" -C "$WORK/src" # Unpack it.
fi # End of the download step.

python3 "$LODESTAR_ROOT/scripts/prepare.py" "$SOURCE" # Apply Lodestar's names, icons and theme.
export MOZBUILD_STATE_PATH=$WORK/mozbuild # Keep Mozilla's build tools in the work folder, not the home folder.
mkdir -p "$MOZBUILD_STATE_PATH" # Create that folder.
command -v rustup >/dev/null || { echo "error: install Rust from https://rustup.rs first" >&2; exit 1; } # Mozilla's setup doesn't include Rust.
rustup toolchain install 1.94.1 --profile minimal --target aarch64-apple-darwin --target x86_64-apple-darwin # Get the Rust version Mozilla uses.
export RUSTUP_TOOLCHAIN=1.94.1 # Use that version for this build only.
export MOZCONFIG=$LODESTAR_ROOT/mozconfigs/$ARCH # Choose the settings for this kind of Mac.
cd "$SOURCE" # Mozilla's build tool runs from the source folder.
./mach build # Compile everything.
./mach package # Collect the finished app.
"$LODESTAR_ROOT/scripts/package.sh" "$ARCH" "$SOURCE/obj-lodestar-$ARCH" # Sign it and make the release file.
