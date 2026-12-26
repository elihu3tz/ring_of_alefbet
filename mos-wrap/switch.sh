# switch: dive into the namespace root, surface, dive back (owner 2026-12-26 13:55)
ROOT_NS="$GITHUB_WORKSPACE"   # root: elihu3tz, ring_of_alefbet checkout on the .els environment
dive()    { DEPTH="${DEPTH:-0}"; DEPTH=$((DEPTH+1)); pushd "$1" >/dev/null; echo "CHNK|switch|dive|$DEPTH|${PWD#$ROOT_NS}"; }
surface() { cd "$ROOT_NS"; echo "CHNK|switch|surface|root=elihu3tz|$(git rev-parse --short HEAD)"; }
redive()  { popd >/dev/null; echo "CHNK|switch|redive|$DEPTH|${PWD#$ROOT_NS}"; }
