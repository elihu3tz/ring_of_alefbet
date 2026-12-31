# runs inside the ymlc.pack shell, with $REST and http://localhost:8762 already up
rc=0; julia --project="$NODEJL/scripts/NodeRuntime" --startup-file=no "$HUB/idles_ring.jl" || rc=$?
[ ! -f x.channel.jsonl ] || cp x.channel.jsonl "$OUT"
echo "CHNK|hub|environment=.els|run=${GITHUB_RUN_ID:-}|exit=$rc"
exit $rc
