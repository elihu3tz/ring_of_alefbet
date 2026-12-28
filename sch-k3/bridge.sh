#!/bin/bash
# bridge.sh: runs inside the ymlc.pack shell (idles-fuses/ymlc.sh): root=@elihu3tz, namespace=elihu3tz, env=.els.
# Builds refs/notes/sch-k3/git-connector-bridge in the runner's own clone from sch-k3/git-connector-bridge.note
# on 6fe1731 (talk/gpt-claude) and prints it. Nothing is pushed.
set +e
S="$GITHUB_WORKSPACE/src"; N="$S/sch-k3/git-connector-bridge.note"; T=6fe1731e57aed574a9f9c5ace66f16b0de5849bd
echo "CHNK|bridge|cwd=$(basename "$PWD")|root=$ROOT|namespace=$NAMESPACE|env=$ENV"
b=$(git hash-object "$N"); echo "CHNK|bridge|note_blob=$b|exit=$?"
git -C "$S" cat-file -e "$T^{commit}"; echo "CHNK|bridge|annotates=$T|exit=$?"
export GIT_AUTHOR_NAME=elihu3tz GIT_AUTHOR_EMAIL=elihu3tz@users.noreply.github.com GIT_COMMITTER_NAME=elihu3tz GIT_COMMITTER_EMAIL=elihu3tz@users.noreply.github.com
git -C "$S" notes --ref=sch-k3/git-connector-bridge add -F "$N" "$T"; echo "CHNK|bridge|git notes add|exit=$?"
r=$(git -C "$S" rev-parse refs/notes/sch-k3/git-connector-bridge); t=$(git -C "$S" rev-parse "$r^{tree}")
echo "CHNK|bridge|refs/notes/sch-k3/git-connector-bridge=$r|tree=$t"
git -C "$S" notes --ref=sch-k3/git-connector-bridge show "$T"; echo "CHNK|bridge|git notes show|exit=$?"
git ls-remote https://github.com/elihu3tz/ring_of_alefbet refs/heads/sch-k3/git-connector-bridge refs/heads/talk/gpt-claude 'refs/notes/sch-k3/*'; echo "CHNK|bridge|ls-remote|exit=$?"
