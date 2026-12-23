# owner 22:41 command, verbatim (run inside a repo whose refs/remotes/origin/* are fetched)
git grep -nE 'asdk_app_sites|link_6b2ad80b|els_status' $(git for-each-ref --format='%(refname)' refs/remotes/origin) 2>/dev/null | cut -c1-200 | head -10; echo "rc=$?"
