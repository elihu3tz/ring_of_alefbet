#!/usr/bin/env bash
# crypto100.sh <file>: the crypto100 signature of a file, "100-round sha256 iterated" as the owner's own files define it
# (WALKSAT full crypto100.txt, 2026-12-30T23:54:44Z: "signature=crypto100 (100-round sha256 iterated)").
# The body is the file without its own crypto100= lines; sha256 runs 100 times, the 32 raw bytes of each round into the next.
# Checked against two of his files whose crypto100= is their last line, balanced_wrapper_core_equivalence and OCTOPUS_unfolded_from_1byte: both ==.
set -uo pipefail
t=$(mktemp -d); grep -v '^crypto100=' -- "$1" > "$t/d" || true
for i in $(seq 100); do openssl dgst -sha256 -binary < "$t/d" > "$t/e"; mv "$t/e" "$t/d"; done
od -An -tx1 -v < "$t/d" | tr -d ' \n'; echo; rm -rf "$t"
