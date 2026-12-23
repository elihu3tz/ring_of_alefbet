#!/bin/tcsh -f
# IDENT=8 | K3 | READ_ONLY
# BASES: 85, 15

set state = U
set depth = null
set limit = U

if ($#argv >= 1) then
    set state = "$argv[1]"
endif

if ($#argv >= 2) then
    set depth = "$argv[2]"
endif

if ($#argv >= 3) then
    set limit = "$argv[3]"
endif

echo "CHNK|RECURSION|$depth|$state"

switch ("$state")
    case T:
        exit 0

    case F:
        exit 1

    case U:
        if ("$depth" == "null" || "$limit" == "U") then
            echo "CHNK|RETURN|U"
            exit 126
        endif

        if ("$depth" !~ [0-9]* || "$depth" =~ *[^0-9]* || "$limit" !~ [0-9]* || "$limit" =~ *[^0-9]*) then
            echo "CHNK|RETURN|U"
            exit 126
        endif

        if ($depth >= $limit) then
            echo "CHNK|RETURN|U"
            exit 126
        endif

        @ depth = $depth + 1

        tcsh -f "$0" U "$depth" "$limit"
        exit $status

    default:
        @ rc = 255 - $status
        exit $rc
endsw

# BASE85: (k){85}+(1-k){85}=(1){85}
# BASE15: (k){15}+(1-k){15}=(1){15}

# CHNK|limit|U
# CHNK|execution|NOT_EXECUTED
