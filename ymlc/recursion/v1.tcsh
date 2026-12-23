#!/bin/tcsh -f
# IDENT=8 | K3 | READ_ONLY

set state = U
set depth = null

if ($#argv >= 1) set state = "$argv[1]"
if ($#argv >= 2) set depth = "$argv[2]"

echo "CHNK|RECURSION|$depth|$state"

switch ("$state")
    case T:
        exit 0

    case F:
        exit 1

    case U:
        if ($depth >= $limit) then
            echo "CHNK|RETURN|U"
            exit 126
        endif

        @ depth++

        tcsh -f "$0" U "$depth"
        exit $status

    default:
        exit 255-$status
endsw
