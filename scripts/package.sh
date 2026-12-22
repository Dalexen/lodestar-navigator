#!/bin/bash
# package.sh: turns a finished build into a signed .app and a zip file for release.
# Usage: scripts/package.sh <x86_64|arm64> <Mozilla build output folder>
set -euo pipefail # Stop at the first error, unset name or failed pipe.

ARCH=${1:?choose x86_64 or arm64} # Which kind of Mac the build is for.
OBJ=${2:?give the build output folder} # Folder that mach wrote to.
ROOT=$(cd "$(dirname "$0")/.." && pwd) # Top folder of this project.
VERSION=$(sed -n 's/^LODESTAR=//p' "$ROOT/VERSION") # Lodestar's own version number.
OUT=$ROOT/dist/$ARCH # Where the finished app goes.
APP="$OUT/Lodestar Navigator.app" # The app itself.
ZIP=$ROOT/dist/Lodestar-Navigator-$VERSION-$ARCH.zip # The file people download.

rm -rf "$OUT" "$ZIP" # Remove output from an earlier run.
mkdir -p "$OUT" # Create the output folder.
ditto "$OBJ/dist/lodestar/Lodestar Navigator.app" "$APP" # Copy the packaged app with its links intact.

PLIST="$APP/Contents/Info.plist" # The app's description file.
for KEY in MozillaDeveloperRepoPath MozillaDeveloperObjPath; do # Entries that name folders on the build computer.
  /usr/libexec/PlistBuddy -c "Delete :$KEY" "$PLIST" 2>/dev/null || true # Remove them, since nobody else needs them.
done # End of the clean-up.

FOUND=$(lipo -archs "$APP/Contents/MacOS/lodestar") # Ask which processor the program is for.
[[ $FOUND == "$ARCH" ]] || { echo "error: expected $ARCH but built $FOUND" >&2; exit 1; } # Never ship the wrong build.

xattr -cr "$APP" # Remove Finder extras that would break signing.
codesign --force --deep --sign - "$APP" # Add an ad-hoc signature, which Apple silicon requires.
codesign --verify --deep --strict "$APP" # Check that the signature covers everything.
ditto -c -k --keepParent "$APP" "$ZIP" # Zip the app the way Finder does.
(cd "$ROOT/dist" && shasum -a 256 "$(basename "$ZIP")" | tee "$(basename "$ZIP").sha256") # Write the checksum.
