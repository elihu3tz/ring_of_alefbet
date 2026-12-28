#!/bin/tcsh -f
# SPDX-License-Identifier: Apache-2.0
# namespace: @elihu3tz
# environment: .els
# frame: tsch
# representation: u8[]
# ident: 8

# RANDOM FET/BLOB
set blob = `git ls-tree -r HEAD | awk '$2=="blob"{print $3}' | sort -u | shuf -n 1`

if ( "$blob" == "" ) exit 2

echo "CHNK|blob|$blob"

# PREFIX
set prefix = "MOS1/FET/WIKIPEDIA"

# SEMANTIC LINK
echo -n "Wikipedia URI: "
set uri = "$<"

if ( "$uri" == "" ) then
    echo "CHNK|fet|relation|U"
    exit 2
endif

# XOF
set x128 = `printf '%s\0%s\0%s' "$prefix" "$blob" "$uri" | openssl dgst -shake128 -xoflen 32 -r | awk '{print $1}'`
set x256 = `printf '%s\0%s\0%s' "$prefix" "$blob" "$uri" | openssl dgst -shake256 -xoflen 64 -r | awk '{print $1}'`

# SUFFIX
echo "CHNK|suffix.xof|$x128|$x256"

# FET RELATION
echo "CHNK|fet|$blob|$uri|$x128|$x256"

# EOF
# NOT_EXECUTED
