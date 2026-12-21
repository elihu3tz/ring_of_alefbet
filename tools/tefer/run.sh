#!/usr/bin/env bash
# Type-check, compile to a temp dir, and run both tests. Writes nothing in the repo.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; root="$(cd "$here/../.." && pwd)"
out="$(mktemp -d)"; trap 'rm -rf "$out"' EXIT
cd "$here"
tsc -p .
tsc -p . --noEmit false --outDir "$out" --rewriteRelativeImportExtensions >/dev/null
mv "$out/inode.jsx" "$out/inode.js"
sed -i 's|"./inode.jsx"|"./inode.js"|' "$out"/*.js
echo '{ "type": "module" }' > "$out/package.json"
node "$out/selftest.js"
node "$out/mount.test.js" "$root"
