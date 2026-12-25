#!/bin/bash
# codes.x — gate of codes, next to channel.x (channel.x unchanged: it keeps :444).
# root=@elihu3tz | namespace=elihu3tz | shell=.ymlc | env=.els | read-only: ls-remote and GET only.
#
# Each code is measured, never assumed. A code that was not observed stays U.
#   200  T  read: the API answered with content
#   443  T  transport: git on the default port answered
#   403  F  refused
#   404  U  not found / waiting (want(read))
#   407  U  proxy wants auth: tunnel not bound
#   444  U  silent close: connection reset, no answer (channel.x's port)
#   447  U  hold: port 447 has no service; reset or timeout, kept as a hold
#
# The codes fold into the 7 fields of the status block (coinversa-schema-fuse.yml):
#   root              = K3 of 200 on repos/elihu3tz/<root repo> with owner == elihu3tz
#   desired_env       = .els (declared; this gate cannot set an environment)
#   mcp_server        = K3 of 443
#   runtime_connected = AND(200, 443), with 403 -> F, and 407/444/447 -> U
#   reason            = the meaning of the first code that is not T, in the order 403 407 404 444 447
#   execution         = NOT_EXECUTED (the gate only reads)
#   disposition       = PASS when all T, REFUSED when any F, otherwise HOLD_UNVERIFIED
# AND is strong Kleene: F wins, then U, then T.

export GIT_TERMINAL_PROMPT=0
OWNER=elihu3tz
ROOT_REPO=${ROOT_REPO:-ring_of_alefbet}
TARGETS=${TARGETS:-"foldo1 ring-map ring_of_alefbet"}
T_OUT=${T_OUT:-12}

declare -A SEEN=()          # code -> K3 observed for it
k3_and() { local r=T x; for x in "$@"; do [ "$x" = F ] && { echo F; return; }; [ "$x" = U ] && r=U; done; echo $r; }
mark() { SEEN[$1]=$2; }

# --- ports: 443 (default), 444, 447, on the root repo ---
port_probe() {   # port_probe <port>
  local port=$1 url rc out
  url="https://github.com/$OWNER/$ROOT_REPO.git"; [ "$port" != 443 ] && url="https://github.com:$port/$OWNER/$ROOT_REPO.git"
  out=$(timeout "${T_OUT}s" git -c credential.helper= -c http.followRedirects=false ls-remote "$url" HEAD 2>&1); rc=$?
  local why=ok
  case "$rc:$out" in
    0:*) why=answered ;;
    124:*) why=timeout ;;
    *"reset by peer"*|*"Empty reply"*) why=reset ;;
    *" 407"*|*"Proxy Authentication"*) why=proxy407 ;;
    *" 403"*) why=refused403 ;;
    *) why=other ;;
  esac
  echo "CHNK|gate|port|$port|git_exit=$rc|$why"
  [ "$why" = proxy407 ] && mark 407 U
  [ "$why" = refused403 ] && mark 403 F
  if [ "$port" = 443 ]; then [ $rc = 0 ] && mark 443 T || mark 443 F
  else mark "$port" U; fi       # 444 and 447: no service; any non-answer is a silent close or hold
}
for p in 443 444 447; do port_probe $p; done

# --- HTTP codes from the API, one GET per target ---
ROOT_OK=U
for t in $TARGETS; do
  body=$(gh api -i "repos/$OWNER/$t" 2>&1); code=$(sed -n '1s/^HTTP\/[0-9.]* \([0-9]*\).*/\1/p' <<< "$body")
  [ -z "$code" ] && code=$(grep -oE 'HTTP [0-9]{3}' <<< "$body" | head -1 | cut -d' ' -f2)
  owner=$(grep -oE '"owner":\{"login":"[^"]+"' <<< "$body" | head -1 | sed 's/.*"login":"//;s/"$//')
  # A 403 from the runner's own scope (not GitHub refusing the repo) is not F: it is U, scope of where the gate runs.
  if [ "$code" = 403 ] && grep -q -E 'not enabled for this session|sessions are bound' <<< "$body"; then
    echo "CHNK|gate|api|$t|http=403|scope=runner|U"; SCOPE403=1; continue
  fi
  echo "CHNK|gate|api|$t|http=${code:-none}|owner=${owner:-U}"
  case "$code" in
    200) mark 200 T; [ "$t" = "$ROOT_REPO" ] && { [ "$owner" = "$OWNER" ] && ROOT_OK=T || ROOT_OK=F; } ;;
    403) mark 403 F ;;
    404) mark 404 U ;;
    407) mark 407 U ;;
  esac
done

# --- the code table: observed or U ---
for c in 200 443 403 404 407 444 447; do echo "CHNK|gate|code|$c|${SEEN[$c]:-U}|seen=$([ -n "${SEEN[$c]}" ] && echo T || echo F)"; done

# --- fold into the 7 fields ---
declare -A MEANING=([403]=REFUSED_403 [407]=NODE_ADAPTER_TUNNEL_NOT_BOUND [404]=NOT_FOUND_WAITING [444]=SILENT_CLOSE_444 [447]=HOLD_447)
mcp=${SEEN[443]:-U}
rt=$(k3_and "${SEEN[200]:-U}" "${SEEN[443]:-U}")
[ -n "${SEEN[403]}" ] && rt=F
for c in 407 444 447; do [ -n "${SEEN[$c]}" ] && [ "$rt" = T ] && rt=U; done
reason=NONE; for c in 403 407 404 444 447; do [ -n "${SEEN[$c]}" ] && { reason=${MEANING[$c]}; break; }; done
[ "$reason" = NONE ] && [ -n "$SCOPE403" ] && reason=RUNNER_SCOPE_403
[ -n "$SCOPE403" ] && [ "$rt" = T ] && rt=U
all=$(k3_and "$ROOT_OK" "$mcp" "$rt")
case $all in T) disp=PASS ;; F) disp=REFUSED ;; *) disp=HOLD_UNVERIFIED ;; esac

printf '{\n  "root": "@%s",\n  "root_k3": "%s",\n  "desired_env": ".els",\n  "mcp_server": "%s",\n  "runtime_connected": "%s",\n  "reason": "%s",\n  "execution": "NOT_EXECUTED",\n  "disposition": "%s"\n}\n' \
  "$OWNER" "$ROOT_OK" "$mcp" "$rt" "$reason" "$disp"
echo "CHNK|gate|codes.x|disposition=$disp|exit=$([ $all = T ] && echo 0 || { [ $all = F ] && echo 1 || echo 126; })"
[ "$all" = T ] && exit 0; [ "$all" = F ] && exit 1; exit 126
