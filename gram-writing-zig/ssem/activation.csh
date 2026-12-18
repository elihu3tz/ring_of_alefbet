#!/bin/csh -f

# SSEM / ACTIVATION SEQUENCE
# T = TRUE, F = FALSE, U = UNKNOWN
# Classification only; no SSEM interpreter is assumed.

set SSEM = "SCH-K3.ssem"

set BASE64 = T
set BASE85 = T
set BASE15 = T
set SHA256 = T
set PREREQUISITE = U
set HANDSHAKE = F

printf 'SSEM|ACTIVATION|%s\n' "$SSEM"

printf 'CHNK|BASE64|SPLIT|%s|57\n' "$BASE64"
printf 'CHNK|CHNK|BASE85|%s\n' "$BASE85"
printf 'CHNK|BUNDLE|BASE15|%s\n' "$BASE15"
printf 'CHNK|RECONSTRUCTION|SHA256|%s\n' "$SHA256"
printf 'CHNK|PREREQUISITE|ef2c6d0|%s\n' "$PREREQUISITE"
printf 'CHNK|HANDSHAKE|EXECUTION|%s\n' "$HANDSHAKE"

@ RESULT = 0

if ( "$BASE64" == "T" && \
     "$BASE85" == "T" && \
     "$BASE15" == "T" && \
     "$SHA256" == "T" && \
     "$PREREQUISITE" == "T" && \
     "$HANDSHAKE" == "T" ) then

    @ RESULT = 1

endif

@ NOT_RESULT = ( $RESULT ^ 1 )

printf 'ROOT|RESULT=%d|NOT_RESULT=%d\n' \
    "$RESULT" "$NOT_RESULT"

if ( $RESULT == 1 ) then
    printf 'SSEM|ACTIVATION|T\n'
    exit 0
else
    printf 'SSEM|ACTIVATION|F\n'
    exit 1
endif
