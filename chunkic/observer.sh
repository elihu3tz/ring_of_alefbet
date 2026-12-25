# chunkic · observer, the owner's sh -c body as pasted (run: sh observer.sh <0..15>)
# BOOLEAN DOMAIN

null=0

# ATTRIBUTE MASKS

REF_MAIN=8
IMPORT_KIT=4
EXPORT_RAW=2
IS_PRIME=1

# SYMBOLIC REFERENCES

head_identity=".git/HEAD"
ref_identity="refs/heads/main"

# INPUT: 4-bit unsigned integer

input="${1:-8}"

case "$input" in
    [0-9]|1[0-5]) ;;
    *) exit 2 ;;
esac

# DECODE

A=$(( (input & REF_MAIN) >> 3 ))
B=$(( (input & IMPORT_KIT) >> 2 ))
C=$(( (input & EXPORT_RAW) >> 1 ))
D=$(( input & IS_PRIME ))

# DAG

NODE_A=0
NODE_B=1
NODE_C=2
NODE_D=3
NODE_OR=4
NODE_NAND=5
NODE_NOT=6
NODE_RESULT=7

# BOOLEAN EVALUATION

OR=$(( C | D ))
NAND=$(( B & OR ))
NOT=$(( ! NAND ))
RESULT=$(( A & NOT ))

NOT_BOOL=$(( ! RESULT ))

# INDEPENDENT TRUTH TABLE

case "$input" in
    8|9|10|11|12) LUT=1 ;;
    *) LUT=0 ;;
esac

# CROSS-CHECK

VERIFIED=$(( RESULT == LUT ))

# LOCAL CWD

CWD=$(pwd -P) || exit 3

# EXPORT

export REF_MAIN IMPORT_KIT EXPORT_RAW IS_PRIME
export A B C D
export OR NAND NOT RESULT NOT_BOOL
export CWD VERIFIED
export head_identity ref_identity

# OUTPUT

printf "CWD=%s\n" "$CWD"
printf "HEAD=%s\n" "$head_identity"
printf "REF=%s\n" "$ref_identity"
printf "INPUT=%s%s%s%s\n" "$A" "$B" "$C" "$D"
printf "BOOL=%s\n" "$RESULT"
printf "NOT_BOOL=%s\n" "$NOT_BOOL"
printf "VERIFIED=%s\n" "$VERIFIED"

[ "$VERIFIED" -eq 1 ]
