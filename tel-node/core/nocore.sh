#!/bin/sh
# nocore.sh: the side without the core. XOR and AND, and a separate NOT. prints "d k n" as gate.c does.
while read -r a b; do
  case "$a$b" in 00|01|10|11) ;; *) exit 2;; esac
  x=$((a^b)); y=$((a&b)); echo "$x $((1-x)) $((1-y))"
done
