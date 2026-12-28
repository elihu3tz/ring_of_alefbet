# owner 2026-12-28 21:47: "נסה לבדוק אם זה משלים את החסר", his command verbatim, at the namespace root
set -u
. mos-wrap/switch.sh 2>/dev/null || { ROOT_NS="$GITHUB_WORKSPACE"; surface() { cd "$ROOT_NS"; echo "CHNK|switch|surface|root=elihu3tz|$(git rev-parse --short HEAD)"; }; }
surface
echo "--- owner command"
bash -lc '/bin/bash -lc "pwd; ls -l -- els-elihu3tz.plugin; ls -A upload | grep -Ei '"'"'esp|plugin'"'"'"'; rc=$?
echo "CHNK|plugin-check|command|exit=$rc"
echo "--- upload/* branches in the namespace"
git ls-remote "https://github.com/elihu3tz/ring_of_alefbet" 'refs/heads/upload/*' | sed 's#\trefs/heads/#|#;s/^/CHNK|branch|/' ; echo "CHNK|plugin-check|ls-remote|exit=${PIPESTATUS[0]}"
exit 0
