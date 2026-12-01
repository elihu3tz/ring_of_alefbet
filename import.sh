#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
test ! -e .git
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
        echo "Use an isolated extraction directory" >&2
        exit 1
fi
python3 verify.py
(
        cd kit/elihu3tz/foldo1/helpers
        test -f suffix.xof
        python3 shake256.py
)
git init -q
git add -A
git commit -qm "kit: raw import"
if [[ "${1:-}" == "--push" ]]; then
        git push https://github.com/elihu3tz/ring_of_alefbet.git HEAD:refs/heads/import/raw
fi
