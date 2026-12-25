#!/bin/sh
# chunkic — boolean observer (the owner's code, unchanged logic)
null=0
REF_MAIN=8
IMPORT_KIT=4
EXPORT_RAW=2
IS_PRIME=1
head_identity=".git/HEAD"
ref_identity="refs/heads/main"
input="${1:-8}"
case "$input" in
    [0-9]|1[0-5]) ;;
    *) exit 2 ;;
esac
A=$(( (input & REF_MAIN) >> 3 ))
B=$(( (input & IMPORT_KIT) >> 2 ))
C=$(( (input & EXPORT_RAW) >> 1 ))
D=$(( input & IS_PRIME ))
NODE_A=0
NODE_B=1
NODE_C=2
NODE_D=3
NODE_OR=4
NODE_NAND=5
NODE_NOT=6
NODE_RESULT=7
OR=$(( C | D ))
NAND=$(( B & OR ))
NOT=$(( ! NAND ))
RESULT=$(( A & NOT ))
NOT_BOOL=$(( ! RESULT ))
case "$input" in
    8|9|10|11|12) LUT=1 ;;
    *) LUT=0 ;;
esac
VERIFIED=$(( RESULT == LUT ))
CWD=$(pwd -P) || exit 3
export REF_MAIN IMPORT_KIT EXPORT_RAW IS_PRIME
export A B C D
export OR NAND NOT RESULT NOT_BOOL
export CWD VERIFIED
export head_identity ref_identity
printf "CWD=%s\n" "$CWD"
printf "HEAD=%s\n" "$head_identity"
printf "REF=%s\n" "$ref_identity"
printf "INPUT=%s%s%s%s\n" "$A" "$B" "$C" "$D"
printf "BOOL=%s\n" "$RESULT"
printf "NOT_BOOL=%s\n" "$NOT_BOOL"
printf "VERIFIED=%s\n" "$VERIFIED"
[ "$VERIFIED" -eq 1 ]
